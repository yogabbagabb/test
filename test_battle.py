import pytest

from battle import Monster, Team, battle


@pytest.fixture
def team1():
    return Team("Team 1", [Monster("Monster 1", 20, 10, "water", "grass")])

@pytest.fixture
def team2():
    return Team("Team 2", [Monster("Monster 2", 20, 10, "dude", "chicken")])

@pytest.fixture
def team3():
    return Team("Team 3", [Monster("Monster 3", 5, 10, "person", "mickey")])

@pytest.fixture
def team4():
    return Team("Team 4", [Monster("Monster 4", 5, 10, "fire", "water")])

@pytest.fixture
def team5():
    return Team("Team 5", [Monster("Monster 5", 5, 10, "water", "grass"), Monster("Monster 6", 5, 10, "grass", "fire")])

class TestBattle:
    def test_battle(self, team1, team2):
        outcome = battle(team1, team2)
        assert outcome.winning_team == team1
        assert len(outcome.message_log) == 7
        assert outcome.message_log[0] == "Team Team 1 turn"
        assert outcome.message_log[1] == "Monster 1 attacks Monster 2 for 10 damage."
        assert outcome.message_log[2] == "Team Team 2 turn"
        assert outcome.message_log[3] == "Monster 2 attacks Monster 1 for 10 damage."
        assert outcome.message_log[4] == "Team Team 1 turn"
        assert outcome.message_log[5] == "Monster 1 attacks Monster 2 for 10 damage."
        assert outcome.message_log[6] == "Monster 2 defeated"


    def test_battle_team1_loses(self, team3, team2):
        outcome = battle(team3, team2)
        assert outcome.winning_team == team2
        assert len(outcome.message_log) == 5
        assert outcome.message_log[0] == "Team Team 3 turn"
        assert outcome.message_log[1] == "Monster 3 attacks Monster 2 for 10 damage."
        assert outcome.message_log[2] == "Team Team 2 turn"
        assert outcome.message_log[3] == "Monster 2 attacks Monster 3 for 10 damage."
        assert outcome.message_log[4] == "Monster 3 defeated"

    def test_battle_team2_loses(self, team1, team3):
        outcome = battle(team1, team3)
        assert outcome.winning_team == team1
        assert len(outcome.message_log) == 3
        assert outcome.message_log[0] == "Team Team 1 turn"
        assert outcome.message_log[1] == "Monster 1 attacks Monster 3 for 10 damage."
        assert outcome.message_log[2] == "Monster 3 defeated"

    def test_battle_team1_has_advantage(self, team1, team4):
        outcome = battle(team1, team4)
        assert outcome.winning_team == team1
        # assert len(outcome.message_log) == 4
        assert outcome.message_log[0] == "Team Team 1 turn"
        assert outcome.message_log[1] == "Monster 1 has advantage over Monster 4"
        assert outcome.message_log[2] == "Monster 1 attacks Monster 4 for 20 damage."
        assert outcome.message_log[3] == "Monster 4 defeated"

    def test_battle_team5_has_advantage(self, team5, team1):
        outcome = battle(team5, team1)
        assert outcome.winning_team == team5
        # assert len(outcome.message_log) == 4
        assert outcome.message_log[0] == "Team Team 5 turn"
        assert outcome.message_log[1] == "Monster 6 has advantage over Monster 1"
        assert outcome.message_log[2] == "Monster 6 attacks Monster 1 for 20 damage."
        assert outcome.message_log[3] == "Monster 1 defeated"