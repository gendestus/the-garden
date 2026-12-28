def resolve(positions, carried, ground, actions, priority, capacity):
    start_carried = dict(carried)
    start_ground = dict(ground)
    new_carried = dict(carried)
    new_ground = dict(ground)
    reserved = {aid: 0 for aid in carried}
    for aid in priority:
        act = actions.get(aid, ('wait',))
        if not act or act[0] == 'wait':
            continue
        kind = act[0]
        if kind == 'drop':
            if start_carried.get(aid, 0) > 0:
                new_carried[aid] -= 1
                cell = positions[aid]
                new_ground[cell] = new_ground.get(cell, 0) + 1
        elif kind == 'take':
            cell = positions[aid]
            if start_ground.get(cell, 0) > 0 and new_ground.get(cell, 0) > 0 and capacity - start_carried.get(aid, 0) - reserved.get(aid, 0) > 0:
                new_carried[aid] += 1
                reserved[aid] = reserved.get(aid, 0) + 1
                if new_ground[cell] == 1:
                    del new_ground[cell]
                else:
                    new_ground[cell] -= 1
        elif kind == 'give':
            if len(act) < 2:
                continue
            target = act[1]
            if target not in positions or target == aid:
                continue
            x1, y1 = positions[aid]
            x2, y2 = positions[target]
            if abs(x1 - x2) + abs(y1 - y2) != 1:
                continue
            if start_carried.get(aid, 0) <= 0:
                continue
            if capacity - start_carried.get(target, 0) - reserved.get(target, 0) <= 0:
                continue
            new_carried[aid] -= 1
            new_carried[target] += 1
            reserved[target] = reserved.get(target, 0) + 1
    return new_carried, new_ground
