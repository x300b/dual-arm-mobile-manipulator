"""Independent simulated mobile manipulation mission coordinator."""
from dataclasses import dataclass
from enum import Enum,auto
import math

class Phase(Enum):
    NAVIGATE=auto()
    ALIGN=auto()
    GRASP=auto()
    LIFT=auto()
    DELIVER=auto()
    RELEASE=auto()
    DONE=auto()
    FAULT=auto()

@dataclass
class Feedback:
    arrived:bool=False
    aligned:bool=False
    left_grasp:bool=False
    right_grasp:bool=False
    lift_ready:bool=False
    obstacle:bool=False

class Mission:
    def __init__(self,timeout=50):
        self.phase=Phase.NAVIGATE;self.age=0;self.timeout=timeout
    def step(self,f):
        if self.phase in {Phase.DONE,Phase.FAULT}:return self.phase
        self.age+=1
        if self.age>self.timeout or f.obstacle:
            self.phase=Phase.FAULT;return self.phase
        transitions={
            Phase.NAVIGATE:(f.arrived,Phase.ALIGN),
            Phase.ALIGN:(f.aligned,Phase.GRASP),
            Phase.GRASP:(f.left_grasp and f.right_grasp,Phase.LIFT),
            Phase.LIFT:(f.lift_ready,Phase.DELIVER),
            Phase.DELIVER:(f.arrived,Phase.RELEASE),
            Phase.RELEASE:(not f.left_grasp and not f.right_grasp,Phase.DONE)}
        if self.phase in {Phase.LIFT,Phase.DELIVER} and not(f.left_grasp and f.right_grasp):
            self.phase=Phase.FAULT;return self.phase
        ready,next_phase=transitions[self.phase]
        if ready:self.phase=next_phase;self.age=0
        return self.phase

def planar_ik(x,y,l1=.3,l2=.28):
    c=(x*x+y*y-l1*l1-l2*l2)/(2*l1*l2)
    if abs(c)>1:raise ValueError("Target outside workspace")
    q2=math.acos(c)
    q1=math.atan2(y,x)-math.atan2(l2*math.sin(q2),l1+l2*c)
    return q1,q2

if __name__=="__main__":
    mission=Mission()
    for feedback in [Feedback(arrived=True),Feedback(aligned=True),Feedback(left_grasp=True,right_grasp=True),
        Feedback(left_grasp=True,right_grasp=True,lift_ready=True),Feedback(arrived=True,left_grasp=True,right_grasp=True),Feedback()]:
        print(mission.step(feedback).name)
    assert mission.phase is Phase.DONE
    print(planar_ik(.4,.2))

