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
        self.monster_list = monster_list if monster_list is not None else []

    def choose_monster(self, opponent_monster: Monster = None) -> Monster:
        if not self.monster_list:
            raise ValueError("No monsters in team")
        monster_idx = max(
            range(len(self.monster_list)),
            key=lambda i: get_damage_multiplier(self.monster_list[i], opponent_monster)[0],
        )
        self.monster_list[0], self.monster_list[monster_idx] = (
            self.monster_list[monster_idx],
            self.monster_list[0],
        )
        return self.monster_list[0]


class Outcome:
    def __init__(self, winning_team, message_log: list[str]):
        self.winning_team = winning_team
        self.message_log = message_log if message_log is not None else []


def get_damage_multiplier(monster1: Monster, monster2: Monster) -> tuple[float, str | None]:
    if (
        monster1.type is not None
        and monster2.weakness is not None
        and monster1.type == monster2.weakness
    ):
        return (2, f"{monster1.name} has advantage over {monster2.name}")
    elif (
        monster2.type is not None
        and monster1.weakness is not None
        and monster2.type == monster1.weakness
    ):
        return (0.5, f"{monster2.name} has advantage over {monster1.name}")
    else:
        return (1, None)


def do_turn(team1: Team, team2: Team, message_log: list[str]) -> bool:
    monster2 = team2.monster_list[0]
    message_log.append(f"Team {team1.name} turn")
    monster1 = team1.choose_monster(monster2)
    multiplier, message = get_damage_multiplier(monster1, monster2)
    if message:
        message_log.append(message)
    monster2.life_points = floor(monster2.life_points - monster1.attack_strength * multiplier)

    message_log.append(
        f"{monster1.name} attacks {monster2.name} for {monster1.attack_strength * multiplier} damage."
    )
    if monster2.life_points <= 0:
        message_log.append(f"{monster2.name} defeated")
        team2.monster_list.pop()
        return False
    return True


def battle(team1: Team, team2: Team) -> Outcome:
    """
    Ideate on solution
    Alternate between two stacks
    """
    monster_list1 = team1.monster_list
    monster_list2 = team2.monster_list
    message_log = []
    while monster_list1 and monster_list2:
        go_on = do_turn(team1, team2, message_log)
        if not go_on:
            break
        go_on = do_turn(team2, team1, message_log)
        if not go_on:
            break

    return Outcome(team1 if monster_list1 else team2, message_log)
