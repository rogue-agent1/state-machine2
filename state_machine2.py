#!/usr/bin/env python3
"""Finite state machine with guards, actions, and hierarchical states."""
import sys

class Transition:
    def __init__(self, target, guard=None, action=None):
        self.target, self.guard, self.action = target, guard, action

class State:
    def __init__(self, name, on_enter=None, on_exit=None):
        self.name, self.on_enter, self.on_exit = name, on_enter, on_exit
        self.transitions = {}
    def add_transition(self, event, target, guard=None, action=None):
        self.transitions[event] = Transition(target, guard, action)

class StateMachine:
    def __init__(self, initial):
        self.states = {}; self.current = None; self.initial = initial
        self.history = []; self.context = {}
    def add_state(self, state):
        self.states[state.name] = state
    def start(self):
        self.current = self.states[self.initial]
        self.history.append(self.current.name)
        if self.current.on_enter: self.current.on_enter(self.context)
    def send(self, event):
        if not self.current: return False
        trans = self.current.transitions.get(event)
        if not trans: return False
        if trans.guard and not trans.guard(self.context): return False
        if self.current.on_exit: self.current.on_exit(self.context)
        if trans.action: trans.action(self.context)
        self.current = self.states[trans.target]
        self.history.append(self.current.name)
        if self.current.on_enter: self.current.on_enter(self.context)
        return True
    def in_state(self, name): return self.current and self.current.name == name

def main():
    if len(sys.argv) < 2: print("Usage: state_machine2.py <demo|test>"); return
    if sys.argv[1] == "test":
        # Traffic light
        sm = StateMachine("red")
        red = State("red"); yellow = State("yellow"); green = State("green")
        red.add_transition("next", "green")
        green.add_transition("next", "yellow")
        yellow.add_transition("next", "red")
        sm.add_state(red); sm.add_state(yellow); sm.add_state(green)
        sm.start(); assert sm.in_state("red")
        sm.send("next"); assert sm.in_state("green")
        sm.send("next"); assert sm.in_state("yellow")
        sm.send("next"); assert sm.in_state("red")
        assert sm.history == ["red", "green", "yellow", "red"]
        assert not sm.send("invalid")
        # Guards
        sm2 = StateMachine("locked")
        locked = State("locked"); unlocked = State("unlocked")
        locked.add_transition("coin", "unlocked", action=lambda ctx: ctx.update({"coins": ctx.get("coins", 0) + 1}))
        unlocked.add_transition("push", "locked", guard=lambda ctx: ctx.get("coins", 0) > 0)
        sm2.add_state(locked); sm2.add_state(unlocked)
        sm2.start(); assert sm2.in_state("locked")
        sm2.send("coin"); assert sm2.in_state("unlocked")
        assert sm2.context["coins"] == 1
        sm2.send("push"); assert sm2.in_state("locked")
        # Enter/exit callbacks
        log = []
        s1 = State("A", on_enter=lambda c: log.append("enter_A"), on_exit=lambda c: log.append("exit_A"))
        s2 = State("B", on_enter=lambda c: log.append("enter_B"))
        s1.add_transition("go", "B")
        sm3 = StateMachine("A"); sm3.add_state(s1); sm3.add_state(s2)
        sm3.start(); assert "enter_A" in log
        sm3.send("go"); assert "exit_A" in log and "enter_B" in log
        print("All tests passed!")
    else:
        sm = StateMachine("idle")
        for name in ["idle", "running", "paused"]:
            sm.add_state(State(name))
        sm.states["idle"].add_transition("start", "running")
        sm.states["running"].add_transition("pause", "paused")
        sm.states["paused"].add_transition("resume", "running")
        sm.start()
        for evt in ["start", "pause", "resume"]:
            sm.send(evt); print(f"  {evt} -> {sm.current.name}")

if __name__ == "__main__": main()
