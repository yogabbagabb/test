class Monster:
    def __init__(self, name, life_points, attack_strength):
        self.name = name
        self.life_points = life_points
        self.attack_strength = attack_strength

class Team:
    def __init__(self, name, monster_list: list[Monster] = []):
        self.name = name
        self.monster_list = monster_list

class Outcome:
    def __init__(self, winning_team, message_log: list[str] = []):
        self.winning_team = winning_team
        self.message_log = message_log

def battle(team1: Team, team2: Team) -> Outcome:
    '''
    Ideate on solution
    Alternate between two stacks
    '''
    monster_list1 = team1.monster_list
    monster_list2 = team2.monster_list
    message_log = []
    while monster_list1 and monster_list2:
        monster1, monster2 = monster_list1[0], monster_list2[0]
        message_log.append(f"Team {team1.name} turn")
        monster2.life_points -= monster1.attack_strength
        message_log.append(f"{monster1.name} attacks {monster2.name} for {monster1.attack_strength} damage.")  # noqa: E501
        if monster2.life_points <= 0:
            message_log.append(f"{monster2.name} defeated")
            monster_list2.pop()
        if monster_list2:
            monster2 = monster_list2[0]
        else:
            break

        message_log.append(f"Team {team2.name} turn")
        monster1.life_points -= monster2.attack_strength
        message_log.append(f"{monster2.name} attacks {monster1.name} for {monster2.attack_strength} damage.")  # noqa: E501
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





    