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
        max_damage = 0
        chosen_monster_idx = 0
        for idx, monster in enumerate(self.monster_list):
            if monster.type == opponent_monster.weakness:
                damage = monster.attack_strength * 2
            elif opponent_monster.type == monster.weakness:
                damage = monster.attack_strength * 0.5
            else:
                damage = monster.attack_strength
            if damage > max_damage:
                max_damage = damage
                chosen_monster_idx = idx
        self.monster_list[chosen_monster_idx], self.monster_list[0] = (
            self.monster_list[0],
            self.monster_list[chosen_monster_idx],
        )  # noqa: E501
        return self.monster_list[0]


class Outcome:
    def __init__(self, winning_team, message_log: list[str]):
        self.winning_team = winning_team
        self.message_log = message_log if message_log is not None else []


def battle(team1: Team, team2: Team) -> Outcome:
    """
    Ideate on solution
    Alternate between two stacks
    """
    monster_list1 = team1.monster_list
    monster_list2 = team2.monster_list
    message_log = []
    while monster_list1 and monster_list2:
        monster1, monster2 = monster_list1[0], monster_list2[0]
        message_log.append(f"Team {team1.name} turn")
        monster1 = team1.choose_monster(monster2)
        if (
            monster1.type is not None
            and monster2.weakness is not None
            and monster1.type == monster2.weakness
        ):
            message_log.append(f"{monster1.name} has advantage over {monster2.name}")
            multiplier = 2
        elif (
            monster2.type is not None
            and monster1.weakness is not None
            and monster2.type == monster1.weakness
        ):
            message_log.append(f"{monster2.name} has advantage over {monster1.name}")
            multiplier = 0.5
        else:
            multiplier = 1
        monster2.life_points -= monster1.attack_strength * multiplier
        monster2.life_points = floor(monster2.life_points)

        message_log.append(
            f"{monster1.name} attacks {monster2.name} for {monster1.attack_strength * multiplier} damage."
        )  # noqa: E501
        if monster2.life_points <= 0:
            message_log.append(f"{monster2.name} defeated")
            monster_list2.pop()
        if monster_list2:
            monster2 = monster_list2[0]
        else:
            break

        message_log.append(f"Team {team2.name} turn")
        monster2 = team2.choose_monster(monster1)
        if (
            monster2.type is not None
            and monster1.weakness is not None
            and monster2.type == monster1.weakness
        ):
            message_log.append(f"{monster2.name} has advantage over {monster1.name}")
            multiplier = 2
        elif (
            monster1.type is not None
            and monster2.weakness is not None
            and monster1.type == monster2.weakness
        ):
            message_log.append(f"{monster1.name} has advantage over {monster2.name}")
            multiplier = 0.5
        else:
            multiplier = 1
        monster1.life_points -= monster2.attack_strength * multiplier
        monster1.life_points = floor(monster1.life_points)
        message_log.append(
            f"{monster2.name} attacks {monster1.name} for {monster2.attack_strength * multiplier} damage."
        )  # noqa: E501
        if monster1.life_points <= 0:
            message_log.append(f"{monster1.name} defeated")
            monster_list1.pop()
        if monster_list1:
            monster1 = monster_list1[0]
        else:
            break

    if monster_list1:
        return Outcome(team1, message_log)
    else:
        return Outcome(team2, message_log)
