import json
import pandas as pd
import random
import itertools
import math

class Tournament:
    """Represents a fuel efficiency tournament where teams compete using sponsored cars."""
    
    def __init__(self, config_path):
        """Initializes the tournament by reading the configuration file."""
        with open(config_path, 'r') as file:
            config = json.load(file)

        self.name = config["tournament_name"]
        self.data_path = config["data_path"]
        self.nteams = config.get("nteams", 16)
        self.default_low = config["default_low"]
        self.default_high = config["default_high"]
        self.default_incr = config["default_incr"]

        if not isinstance(self.nteams, int):
            raise TypeError("The number of teams must be an integer.")
        assert self.nteams > 0, "The number of teams must be positive and non-zero."
        assert (self.nteams & (self.nteams - 1)) == 0, "The number of teams must be a power of 2."

        self.teams = []
        self.champion = None
        self.data = pd.read_csv(self.data_path)

    def __repr__(self):
        return f"Tournament('{self.name}', {self.nteams} teams)"

    def __str__(self):
        return f"{self.name} with {self.nteams} teams competing for fuel efficiency."

    def generate_sponsors(self, sponsor_list=None, low=None, high=None, incr=None, fixed_budget=None):
        """Assigns sponsors and budgets to teams."""
        available_makes = list(self.data["Make"].unique())
        random.shuffle(available_makes)

        if sponsor_list:
            sponsor_list = sponsor_list[:self.nteams]  # Ensure it does not exceed team count
        else:
            sponsor_list = available_makes[:self.nteams]

        budgets = []
        if fixed_budget:
            assert self.default_low <= fixed_budget <= self.default_high, "Fixed budget out of range."
            budgets = [fixed_budget] * self.nteams
        else:
            low = low or self.default_low
            high = high or self.default_high
            incr = incr or self.default_incr
            budgets = [random.randint(low // incr, high // incr) * incr for _ in range(self.nteams)]

        self.sponsors = list(zip(sponsor_list, budgets))

    def generate_teams(self):
        """Creates teams with assigned sponsors and budgets."""
        self.teams = [self.Team(sponsor, budget) for sponsor, budget in self.sponsors]

    class Team:
        """Represents a team in the tournament."""
        
        def __init__(self, sponsor, budget):
            self.sponsor = sponsor
            self.budget = budget
            self.inventory = []
            self.active = True
            self.win_record = []
        
        def __str__(self):
            return f"Team sponsored by {self.sponsor} with ${self.budget} and {len(self.inventory)} cars."
        
        def __repr__(self):
            return f"Team('{self.sponsor}', {self.budget})"

    def buy_cars(self):
        """Each team purchases their initial inventory."""
        for team in self.teams:
            self._purchase_inventory(team)

    def _purchase_inventory(self, team):
        """Purchases inventory using a greedy algorithm."""
        available_cars = self.data[self.data["Make"] == team.sponsor]
        available_cars = available_cars.sort_values(by="MPG-H", ascending=False)

        budget = team.budget
        for _, car in available_cars.iterrows():
            if budget >= car["Price"]:
                team.inventory.append(car)
                budget -= car["Price"]
        
        team.budget = budget  # Update remaining budget

    def hold_event(self):
        """Executes the tournament matches in a bracket format."""
        while len([team for team in self.teams if team.active]) > 1:
            active_teams = [team for team in self.teams if team.active]
            random.shuffle(active_teams)
            next_round_teams = []

            for team1, team2 in itertools.zip_longest(*[iter(active_teams)] * 2):
                if team2:
                    winner, loser = self._match(team1, team2)
                    next_round_teams.append(winner)
                    winner.budget += 50000  # Award prize
                    self._purchase_inventory(winner)

            for team in active_teams:
                team.active = team in next_round_teams  # Eliminate losing teams

        self.champion = next_round_teams[0]

    def _match(self, team1, team2):
        """Simulates a head-to-head match between two teams."""
        score1 = sum(car["MPG-H"] for car in team1.inventory)
        score2 = sum(car["MPG-H"] for car in team2.inventory)

        if score1 >= score2:
            winner, loser = team1, team2
        else:
            winner, loser = team2, team1

        winner.win_record.append("W")
        loser.win_record.append("L")
        return winner, loser

    def show_win_record(self):
        """Displays tournament match results."""
        for team in sorted(self.teams, key=lambda t: t.sponsor):
            print(f"{team.sponsor}: {team.win_record}")

    def __ge__(self, other):
        """Compares champions' performance."""
        return sum(car["MPG-H"] for car in self.champion.inventory) >= sum(car["MPG-H"] for car in other.champion.inventory)


class Tournament_optimised(Tournament):
    """Optimised version using dynamic programming for car purchasing."""

    def _purchase_inventory(self, team):
        """Uses dynamic programming to find the optimal set of cars within budget."""
        available_cars = self.data[self.data["Make"] == team.sponsor]
        available_cars = available_cars.sort_values(by="Price")

        budget = team.budget
        num_cars = len(available_cars)
        dp = [[0] * (budget + 1) for _ in range(num_cars + 1)]

        # Dynamic Programming table
        for i in range(1, num_cars + 1):
            price = available_cars.iloc[i - 1]["Price"]
            mpg = available_cars.iloc[i - 1]["MPG-H"]
            for j in range(1, budget + 1):
                if price > j:
                    dp[i][j] = dp[i - 1][j]
                else:
                    dp[i][j] = max(dp[i - 1][j], dp[i - 1][j - int(price)] + mpg)

        # Reconstruct the inventory
        j = budget
        for i in range(num_cars, 0, -1):
            if dp[i][j] != dp[i - 1][j]:
                team.inventory.append(available_cars.iloc[i - 1])
                j -= int(available_cars.iloc[i - 1]["Price"])

        team.budget = j  # Update remaining budget

class Tournament_optimised(Tournament):
    """Optimised version using dynamic programming for car purchasing."""
    
    def _purchase_inventory(self, team):
        """
        Uses dynamic programming to determine the optimal set of cars within budget.
        This guarantees the best possible MPG-H score within the available budget.
        """
        available_cars = self.data[self.data["Make"] == team.sponsor]
        available_cars = available_cars.sort_values(by="Price").reset_index(drop=True)

        if available_cars.empty:
            return

        budget = team.budget
        num_cars = len(available_cars)

        # Dynamic Programming Table
        dp = [[0] * (budget + 1) for _ in range(num_cars + 1)]

        # Fill DP table
        for i in range(1, num_cars + 1):
            price = int(available_cars.iloc[i - 1]["Price"])  # Convert to integer
            mpg = available_cars.iloc[i - 1]["MPG-H"]

            for j in range(1, budget + 1):
                if price > j:
                    dp[i][j] = dp[i - 1][j]
                else:
                    dp[i][j] = max(dp[i - 1][j], dp[i - 1][j - price] + mpg)

        # Backtracking to find which cars were chosen
        j = budget
        for i in range(num_cars, 0, -1):
            if dp[i][j] != dp[i - 1][j]:  # If the value changed, the car was included
                team.inventory.append(available_cars.iloc[i - 1])
                j -= int(available_cars.iloc[i - 1]["Price"])

        team.budget = j  # Update remaining budget
