import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from navigation.planner import astar

class AStarTests(unittest.TestCase):
    def test_clear_grid_is_shortest_and_includes_endpoints(self):
        r=astar(8,7,(0,0),(7,6),[])
        self.assertTrue(r.found); self.assertEqual(r.path[0],(0,0)); self.assertEqual(r.path[-1],(7,6)); self.assertEqual(r.path_length,13)
    def test_multiple_obstacles_are_avoided(self):
        blocked={(3,y) for y in range(6) if y!=4}|{(5,y) for y in range(6) if y!=1}
        r=astar(9,7,(0,3),(8,3),blocked)
        self.assertTrue(r.found); self.assertTrue(set(r.path).isdisjoint(blocked))
        self.assertTrue(all(abs(a[0]-b[0])+abs(a[1]-b[1])==1 for a,b in zip(r.path,r.path[1:])))
    def test_narrow_one_cell_passage(self):
        blocked={(2,y) for y in range(5) if y!=2}
        r=astar(5,5,(0,2),(4,2),blocked)
        self.assertTrue(r.found); self.assertEqual(r.path_length,4)
    def test_fully_blocked_route_is_unreachable(self):
        r=astar(5,5,(0,2),(4,2),{(2,y) for y in range(5)})
        self.assertFalse(r.found); self.assertIn('No traversable route',r.reason)
    def test_start_occupied(self):
        r=astar(4,4,(1,1),(3,3),{(1,1)})
        self.assertFalse(r.found); self.assertIn('start',r.reason)
    def test_goal_occupied(self):
        r=astar(4,4,(1,1),(3,3),{(3,3)})
        self.assertFalse(r.found); self.assertIn('destination',r.reason)
    def test_invalid_coordinates_and_dimensions(self):
        self.assertFalse(astar(4,4,(-1,1),(3,3),[]).found)
        self.assertFalse(astar(0,4,(0,0),(0,0),[]).found)
        self.assertFalse(astar(5,5,(1.5,1),(3,3),[]).found)
    def test_start_equals_goal(self):
        r=astar(4,4,(2,2),(2,2),[])
        self.assertTrue(r.found); self.assertEqual(r.path,((2,2),)); self.assertEqual(r.path_length,0)
    def test_dynamic_obstacle_changes_route(self):
        original=astar(8,5,(0,2),(7,2),[])
        changed=astar(8,5,(0,2),(7,2),{original.path[3]})
        self.assertTrue(changed.found); self.assertNotIn(original.path[3],changed.path); self.assertGreater(changed.path_length,original.path_length)

if __name__=='__main__': unittest.main()
