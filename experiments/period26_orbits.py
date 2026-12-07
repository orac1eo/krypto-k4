"""Factorized certificate for simultaneous alphabet-reversal orbits."""

from bisect import bisect_right
from hashlib import sha256


def integer_hash(values):
    return sha256(('\n'.join(map(str, values))+'\n').encode('ascii')).hexdigest()


def certify(alphabets, groups):
    ids = {alphabet: i for i, alphabet in enumerate(alphabets)}
    reverse = [ids[alphabet[::-1]] for alphabet in alphabets]
    if any(reverse[reverse[i]] != i or reverse[i] == i for i in range(len(alphabets))):
        raise ValueError('Reversal must be a fixed-point-free involution')
    locations = []
    for side in (0, 1):
        mapping = {}
        for group, members in enumerate(groups):
            for position, identity in enumerate(members[side]):
                if identity in mapping:
                    raise ValueError('An alphabet occurs in multiple groups')
                mapping[identity] = (group, position)
        if set(mapping) != set(range(len(alphabets))):
            raise ValueError('Group membership does not partition the catalogue')
        locations.append(mapping)
    ends, dense_ends, canonical, records = [0], [0], [], []
    partners = []
    for g, (left, right) in enumerate(groups):
        targets = {locations[side][reverse[identity]][0]
                   for side, members in enumerate((left, right)) for identity in members}
        if len(targets) != 1:
            raise ValueError('A group does not reverse to a single group')
        partner = targets.pop()
        partners.append(partner)
        # Earlier group wins; in the fixed group, the plaintext position
        # decides because reversal has no fixed plaintext alphabet.
        slots = [i for i, identity in enumerate(left)
                 if g < partner or (g == partner and i < locations[0][reverse[identity]][1])]
        pair_count = len(left)*len(right)
        retained = len(slots)*len(right)
        records.append(dict(group=g, reverse_group=partner, plaintext_members=len(left),
                            ciphertext_members=len(right), original_start=ends[-1],
                            labelled_pairs=pair_count, canonical_plaintext_members=len(slots),
                            canonical_pairs=retained, canonical_plaintext_slots_sha256=integer_hash(slots)))
        if slots:
            canonical.append(dict(group=g, original_start=ends[-1], plain_slots=slots,
                                  plain=[left[i] for i in slots], cipher=right))
            dense_ends.append(dense_ends[-1]+retained)
        ends.append(ends[-1]+pair_count)
    if partners != list(reversed(range(len(groups)))):
        raise ValueError('Unexpected group involution')
    if len(groups) != 25 or dense_ends[-1]*2 != ends[-1] or dense_ends[-1] != 132665209:
        raise ValueError('Unexpected canonical census')
    certificate = dict(alphabet_count=len(alphabets), reverse_alphabet_ids_sha256=integer_hash(reverse),
                       full_pairs=ends[-1], canonical_pairs=dense_ends[-1], orbit_size=2,
                       fixed_group=12, fixed_alphabets=0, group_partners=partners, groups=records)
    return dict(certificate=certificate, reverse=reverse, locations=locations, full_ends=ends,
                dense_ends=dense_ends, canonical=canonical,
                inverse_slots={row['group']: {slot: i for i, slot in enumerate(row['plain_slots'])}
                               for row in canonical})


def original_ordinal(dense, orbit):
    if not 0 <= dense < orbit['dense_ends'][-1]:
        raise ValueError('Dense ordinal outside canonical census')
    g = bisect_right(orbit['dense_ends'], dense)-1
    row = orbit['canonical'][g]
    left, right = divmod(dense-orbit['dense_ends'][g], len(row['cipher']))
    return row['original_start']+row['plain_slots'][left]*len(row['cipher'])+right


def dense_ordinal(original, orbit):
    if not 0 <= original < orbit['full_ends'][-1]:
        raise ValueError('Original ordinal outside full census')
    g = bisect_right(orbit['full_ends'], original)-1
    inverse = orbit['inverse_slots'].get(g)
    if inverse is None:
        return None
    record = orbit['certificate']['groups'][g]
    left, right = divmod(original-record['original_start'], record['ciphertext_members'])
    if left not in inverse:
        return None
    # Retained groups are exactly 0 through 12, in the original order.
    return orbit['dense_ends'][g]+inverse[left]*record['ciphertext_members']+right


def mate_ordinal(original, alphabets, groups, orbit):
    g = bisect_right(orbit['full_ends'], original)-1
    left, right = divmod(original-orbit['full_ends'][g], len(groups[g][1]))
    reverse = orbit['reverse']
    mate_group, a = orbit['locations'][0][reverse[groups[g][0][left]]]
    other_group, b = orbit['locations'][1][reverse[groups[g][1][right]]]
    if mate_group != other_group:
        raise AssertionError('Reversed pair leaves matching groups')
    return orbit['full_ends'][mate_group]+a*len(groups[mate_group][1])+b
