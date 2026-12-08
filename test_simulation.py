import unittest
from environment import Environment, WALL, SAFE, HAZARD
from pathfinding import bfs_path, weighted_path
from agents import Agent, JohnConnor, T800, T1000
from simulation import Simulation
from main import place_agent
from environment import Environment, WALL, SAFE, HAZARD, MUD, HAZARD_DAMAGE

def reset_config():
    Agent.terrain_aware = False
    JohnConnor.smart_flee = False
    JohnConnor.sprint_policy = "none"
    JohnConnor.sprint_speed = 2.0
    JohnConnor.stamina_max = 10.0
    T1000.search_policy = "wander"


def open_world():
    """5x5 world with no obstacles; the safe zone is at (3, 3)."""
    return Environment(width=5, height=5, obstacle_ratio=0, seed=1)


class TestEnvironment(unittest.TestCase):
    def test_default_size_meets_brief(self):
        env = Environment(seed=1)
        self.assertGreaterEqual(env.width, 20)
        self.assertGreaterEqual(env.height, 20)

    def test_boundaries_are_not_walkable(self):
        env = Environment(seed=1)
        for x, y in [(-1, 0), (0, -1), (env.width, 0), (0, env.height)]:
            self.assertFalse(env.is_walkable(x, y))

    def test_same_seed_same_map(self):
        self.assertEqual(Environment(seed=7).grid, Environment(seed=7).grid)

    def test_different_seed_different_map(self):
        self.assertNotEqual(Environment(seed=1).grid, Environment(seed=2).grid)

    def test_safe_zone_is_walkable_and_marked(self):
        env = Environment(seed=3)
        x, y = env.safe_zone
        self.assertEqual(env.grid[y][x], SAFE)
        self.assertTrue(env.is_walkable(x, y))

    def test_terrain_off_by_default_and_leaves_walls_unchanged(self):
        plain = Environment(seed=5)
        withterrain = Environment(seed=5, terrain=True)
        self.assertEqual(plain.terrain, {})
        self.assertGreater(len(withterrain.terrain), 0)
        self.assertEqual(plain.grid, withterrain.grid)


class TestPathfinding(unittest.TestCase):
    def test_same_cell_gives_empty_path(self):
        self.assertEqual(bfs_path(open_world(), (1, 1), (1, 1)), [])

    def test_shortest_path_length(self):
        self.assertEqual(len(bfs_path(open_world(), (0, 0), (4, 4))), 8)

    def test_fully_walled_off_goal_returns_none(self):
        env = open_world()
        for y in range(env.height):
            env.grid[y][2] = WALL
        self.assertIsNone(bfs_path(env, (0, 0), (4, 4)))

    def test_blocked_cell_is_avoided(self):
        path = bfs_path(open_world(), (0, 0), (2, 0), blocked={(1, 0)})
        self.assertNotIn((1, 0), path)

    def test_weighted_path_detours_around_hazard(self):
        env = open_world()
        env.terrain = {(1, 0): HAZARD}
        self.assertIn((1, 0), bfs_path(env, (0, 0), (2, 0)))
        self.assertNotIn((1, 0), weighted_path(env, (0, 0), (2, 0)))


class TestAgents(unittest.TestCase):
    def setUp(self):
        reset_config()


    def test_health_never_below_zero(self):
        a = T800(0, 0)
        a.take_damage(10_000)
        self.assertEqual(a.health, 0)
        self.assertFalse(a.alive)

    def test_agent_never_moves_into_occupied_cell(self):
        env = open_world()
        a = T800(0, 0)
        moved = a.step_towards(env, (1, 0), blocked={(1, 0)})
        self.assertFalse(moved)
        self.assertEqual(a.pos, (0, 0))

    def test_stamina_recovers_when_not_threatened(self):
        env = open_world()
        JohnConnor.sprint_policy = "close"
        john, t800, t1000 = JohnConnor(0, 0), T800(0, 2), T1000(4, 4)
        sim = Simulation(env, john, t800, t1000)
        john.stamina = 2.0
        john.prepare_step(sim)
        self.assertEqual(john.stamina, 2.5)
        self.assertFalse(john.sprinting)

    def test_sprint_costs_stamina_and_raises_speed(self):
        env = open_world()
        JohnConnor.sprint_policy = "always"
        john, t800, t1000 = JohnConnor(0, 0), T800(0, 2), T1000(3, 0)
        sim = Simulation(env, john, t800, t1000)
        start = john.stamina
        john.prepare_step(sim)
        self.assertTrue(john.sprinting)
        self.assertEqual(john.speed, JohnConnor.sprint_speed)
        self.assertEqual(john.stamina, start - JohnConnor.sprint_cost)

    def test_prediction_projects_john_towards_safe_zone(self):
        env = open_world()                       
        john, t800, t1000 = JohnConnor(0, 0), T800(4, 4), T1000(4, 0)
        sim = Simulation(env, john, t800, t1000)
        t1000.last_seen_john = (0, 0)
        t1000.last_seen_step = 0
        sim.step_count = 4                       
        target = t1000._predicted_position(env, sim)
        self.assertEqual(abs(target[0]) + abs(target[1]), 5)

    def test_predict_policy_uses_predict_state_when_sight_lost(self):
        env = open_world()
        T1000.search_policy = "predict"
        john, t800, t1000 = JohnConnor(0, 0), T800(0, 4), T1000(4, 4)
        t1000.vision_range = 1                   
        t1000.last_seen_john = (0, 0)
        t1000.last_seen_step = 0
        sim = Simulation(env, john, t800, t1000)
        sim.step_count = 2
        t1000.update(env, sim)
        self.assertEqual(t1000.state, "PREDICT")


class TestSimulation(unittest.TestCase):
    def setUp(self):
        reset_config()
        self.env = open_world()
        self.john, self.t800, self.t1000 = JohnConnor(3, 3), T800(0, 2), T1000(4, 0)
        self.sim = Simulation(self.env, self.john, self.t800, self.t1000, max_steps=1)

    def test_john_in_safe_zone_ends_simulation(self):
        self.sim.step()
        self.assertEqual(self.sim.result, "JOHN_SAFE")

    def test_john_eliminated(self):
        self.john.pos_before = self.john.pos
        self.john.take_damage(1000)
        self.sim.check_termination()
        self.assertEqual(self.sim.result, "JOHN_ELIMINATED")

    def test_t1000_eliminated(self):
        self.john.x, self.john.y = 0, 0
        self.t1000.take_damage(1000)
        self.sim.check_termination()
        self.assertEqual(self.sim.result, "T1000_ELIMINATED")

    def test_time_limit(self):
        self.john.x, self.john.y = 0, 0
        self.t1000.x, self.t1000.y = 4, 4
        self.sim.step()
        self.assertEqual(self.sim.result, "TIME_LIMIT")

    def test_t1000_hits_john_when_adjacent(self):
        self.john.x, self.john.y = 1, 1
        self.t1000.x, self.t1000.y = 1, 2
        self.sim.resolve_interactions()
        self.assertEqual(self.john.health, 100 - self.t1000.damage)

    def test_no_damage_to_john_in_safe_zone(self):
        self.t1000.x, self.t1000.y = 3, 2
        self.sim.resolve_interactions()
        self.assertEqual(self.john.health, 100)

    def test_same_seed_gives_same_outcome(self):
        def run(seed):
            env = Environment(seed=seed)
            occ = set()
            j = place_agent(JohnConnor, env, occ, anchor=env.safe_zone, min_dist=20)
            g = place_agent(T800, env, occ, anchor=j.pos, max_dist=6)
            t = place_agent(T1000, env, occ, anchor=j.pos, min_dist=6, max_dist=12)
            sim = Simulation(env, j, g, t, max_steps=200)
            while not sim.is_finished():
                sim.step()
            return sim.result, sim.step_count, j.health

        self.assertEqual(run(42), run(42))

    def test_stamina_stays_within_limits_over_a_run(self):
        JohnConnor.sprint_policy = "always"
        JohnConnor.stamina_max = 5
        env = Environment(seed=42)
        occ = set()
        j = place_agent(JohnConnor, env, occ, anchor=env.safe_zone, min_dist=20)
        g = place_agent(T800, env, occ, anchor=j.pos, max_dist=6)
        t = place_agent(T1000, env, occ, anchor=j.pos, min_dist=6, max_dist=12)
        sim = Simulation(env, j, g, t, max_steps=200)
        while not sim.is_finished():
            sim.step()
        for row in sim.history:
            self.assertGreaterEqual(row[-2], 0)
            self.assertLessEqual(row[-2], 5)

    def test_no_two_agents_share_a_cell_during_a_run(self):
        env = Environment(seed=42)
        occ = set()
        j = place_agent(JohnConnor, env, occ, anchor=env.safe_zone, min_dist=20)
        g = place_agent(T800, env, occ, anchor=j.pos, max_dist=6)
        t = place_agent(T1000, env, occ, anchor=j.pos, min_dist=6, max_dist=12)
        sim = Simulation(env, j, g, t, max_steps=200)
        while not sim.is_finished():
            sim.step()
            positions = [a.pos for a in sim.agents if a.alive]
            self.assertEqual(len(positions), len(set(positions)))

    def test_adaptive_sprints_at_long_range_only_when_wounded(self):
        env = open_world()
        JohnConnor.sprint_policy = "adaptive"
        JohnConnor.wounded_hp = 80
        john, t800, t1000 = JohnConnor(0, 0), T800(0, 2), T1000(4, 0)   # distance 4
        sim = Simulation(env, john, t800, t1000)
        john.prepare_step(sim)
        self.assertFalse(john.sprinting)            # healthy: conserves stamina
        john.health = 60
        john.prepare_step(sim)
        self.assertTrue(john.sprinting)             # wounded: spends it

    def test_adaptive_still_sprints_when_close_and_healthy(self):
        env = open_world()
        JohnConnor.sprint_policy = "adaptive"
        JohnConnor.wounded_hp = 80
        john, t800, t1000 = JohnConnor(0, 0), T800(0, 2), T1000(2, 0)   # distance 2
        sim = Simulation(env, john, t800, t1000)
        john.prepare_step(sim)
        self.assertTrue(john.sprinting)

    def test_perception_row_recorded_each_step(self):
        self.sim.step()
        self.assertEqual(len(self.sim.perceptions), 1)
        row = self.sim.perceptions[0]
        self.assertEqual(row[0], 1)      
        self.assertEqual(row[1], 1)      
        self.assertEqual(row[4], 4)      

class TestTerrain(unittest.TestCase):
    def setUp(self):
        reset_config()

    def test_hazard_damages_agent_standing_on_it(self):
        env = open_world()
        env.terrain = {(0, 0): HAZARD}
        john, t800, t1000 = JohnConnor(0, 0), T800(4, 4), T1000(4, 0)
        sim = Simulation(env, john, t800, t1000)
        sim.apply_hazards()
        self.assertEqual(john.health, 100 - HAZARD_DAMAGE)
        self.assertEqual(sim.stats["hazard_damage_john"], HAZARD_DAMAGE)

    def test_mud_stuns_agent_after_moving_onto_it(self):
        env = open_world()
        env.terrain = {(3, 3): MUD}    
        john, t800, t1000 = JohnConnor(3, 4), T800(0, 4), T1000(0, 0)
        sim = Simulation(env, john, t800, t1000)
        sim.step()
        self.assertEqual(john.pos, (3, 3))
        self.assertEqual(john.stunned, 1)
        self.assertEqual(sim.stats["mud_stuns_john"], 1)

if __name__ == "__main__":
    unittest.main(verbosity=2)