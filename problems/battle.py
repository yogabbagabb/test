from math import floor


class Monster:
    def __init__(self, name, life_points, attack_strength, type: str = None, weakness: str = None):
        self.name = name
        self.life_points = life_points
        self.attack_strength = attack_strength
        self.type = type
        self.weakness = weakness


class Team:
    def __init__(self, name, monster_list: list[Monster] = None):
        self.name = name
        self.monster_list = monster_list if monster_list else []


class Outcome:
    def __init__(self, winning_team, message_log: list[str] = None):
        self.winning_team = winning_team
        self.message_log = message_log if message_log else []


def get_multiplier(monster1: Monster, monster2: Monster) -> tuple[int, str | None]:
    if monster1.type and monster2.weakness and monster1.type == monster2.weakness:
        return (2, f"{monster1.name} has advantage over {monster2.name}")
    elif monster1.weakness and monster2.type and monster1.weakness == monster2.type:
        return (0.5, f"{monster2.name} has advantage over {monster1.name}")
    return (1, None)


def choose_monster(team1: Team, monster2: Monster) -> Monster:
    monster_list1 = team1.monster_list
    assert len(monster_list1) > 0

    idx_best_monster = max(
        list(range(len(monster_list1))),
        key=lambda i: get_multiplier(monster_list1[i], monster2)[0]
        * monster_list1[i].attack_strength,
    )
    monster_list1[0], monster_list1[idx_best_monster] = (
        monster_list1[idx_best_monster],
        monster_list1[0],
    )
    return monster_list1[0]


def do_turn(team1: Team, team2: Team, message_log: list[str]) -> bool:
    monster_list1, monster_list2 = team1.monster_list, team2.monster_list
    assert len(monster_list1) > 0
    assert len(monster_list2) > 0

    message_log.append(f"Team {team1.name} turn")

    monster2 = team2.monster_list[0]
    monster1 = choose_monster(team1, monster2)
    multiplier, advantage_message = get_multiplier(monster1, monster2)
    if advantage_message:
        message_log.append(advantage_message)
    message_log.append(
        f"{monster1.name} attacks {monster2.name} for {monster1.attack_strength * multiplier} damage."
    )

    monster2.life_points -= multiplier * monster1.attack_strength
    if monster2.life_points <= 0:
        message_log.append(f"{monster2.name} defeated")
        monster_list2.pop(0)
    if len(monster_list1) > 0 and len(monster_list2) > 0:
        return True
    return False


def battle(team1: Team, team2: Team) -> Outcome:
    message_log = []
    go_forward = True
    while go_forward:
        go_forward = do_turn(team1, team2, message_log)
        if not go_forward:
            break
        go_forward = do_turn(team2, team1, message_log)
    print(message_log)
    return Outcome(team1 if team1.monster_list else team2, message_log)
