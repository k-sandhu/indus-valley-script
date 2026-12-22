"""After looking up H-239, H-246 led to another set of figure and count controls."""
from collections import Counter
import sys

sys.dont_write_bytecode = True
from audit import BANNER, NUM, families, load, object_card, save, sign, label  # noqa: E402


def counted(r):
    s = sign(r)
    return any((a == '700' and b in NUM) or (b == '700' and a in NUM)
               for a, b in zip(s, s[1:]))


def main():
    groups = families(load())
    tabs = [g for g in groups.values() if all(r['object_type'] in ('TAB:B', 'TAB:I') for r in g)]
    any_counted = [g for g in tabs if any(counted(r) for r in g)]
    multi = [g for g in any_counted if sum(counted(r) for r in g) >= 2]
    extended = [g for g in any_counted if any(counted(r)
                and set(sign(r)).intersection(('090', '091', '097', '110', '125', '126', '151'))
                for r in g)]
    kind = Counter()
    context = {}
    for k, g in groups.items():
        if not any(sign(r) == BANNER for r in g):
            continue
        others = [r for r in g if sign(r) != BANNER]
        if not others:
            role = 'repeat' if len(g) > 1 else 'no_other_face_in_pool'
        elif any(counted(r) for r in others):
            role = 'strokes_with_700'
        elif any(sign(r) == ('090', '700') for r in others):
            role = '090_700'
        elif any(sign(r) == ('110',) for r in others):
            role = '110'
        else:
            role = 'different_partner'
        kind[role] += 1
        context[label(g[0])] = role
    out = {
        'two_tablet_classes_families': len(tabs), 'with_adjacent_number_and_700': len(any_counted),
        'at_least_two_faces_with_count': [object_card(g) for g in multi],
        'extended_figure_codes_with_adjacent_number_and_700': [object_card(g) for g in extended],
        '125_or_126_and_700': [object_card(g) for g in tabs
                             if any('700' in sign(r) and set(sign(r)).intersection(('125', '126'))
                                    for r in g)],
        'control_H_239': [object_card(g) for g in tabs if label(g[0]) == 'H-239'],
        'fixed_group_counts': dict(kind), 'fixed_group_partners': context}
    save('partners.json', out)


if __name__ == '__main__':
    main()
