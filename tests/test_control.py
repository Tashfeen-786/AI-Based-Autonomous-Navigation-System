import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from navigation.control import Navigator

class ControlTests(unittest.TestCase):
    def test_follows_adjacent_steps_and_arrives(self):
        n=Navigator(6,4,(0,1),(5,1)); self.assertTrue(n.start())
        visited=[n.position]
        while n.status=='running': visited.append(n.step())
        self.assertEqual(n.status,'arrived'); self.assertEqual(n.position,(5,1)); self.assertTrue(all(abs(a[0]-b[0])+abs(a[1]-b[1])==1 for a,b in zip(visited,visited[1:])))
    def test_dynamic_obstacle_replans_before_entry(self):
        n=Navigator(8,5,(0,2),(7,2)); self.assertTrue(n.start()); n.step(); blocked=n.path[n.index+1]
        self.assertTrue(n.add_obstacle(blocked)); n.step()
        self.assertNotEqual(n.position,blocked); self.assertEqual(n.replans,1); self.assertEqual(n.collisions,0)
        while n.status=='running': n.step()
        self.assertEqual(n.status,'arrived')
    def test_unreachable_dynamic_blockage_stops_safely(self):
        n=Navigator(5,3,(0,1),(4,1)); self.assertTrue(n.start()); current=n.position
        n.obstacles.add(n.path[1]); n.obstacles.update({(2,y) for y in range(3)}); n.step()
        self.assertEqual(n.status,'blocked'); self.assertEqual(n.position,current); self.assertEqual(n.collisions,0)
    def test_pause_resume_and_stop(self):
        n=Navigator(6,3,(0,1),(5,1)); self.assertTrue(n.start()); n.step(); position=n.position; n.pause(); self.assertEqual(n.status,'paused'); n.step(); self.assertEqual(n.position,position); n.resume(); self.assertEqual(n.status,'running'); n.stop(); self.assertEqual(n.status,'stopped')
    def test_cannot_place_obstacle_under_robot_or_endpoints(self):
        n=Navigator(6,4,(0,1),(5,1)); self.assertFalse(n.add_obstacle((0,1))); self.assertFalse(n.add_obstacle((5,1)))

if __name__=='__main__': unittest.main()
