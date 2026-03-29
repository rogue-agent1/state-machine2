#!/usr/bin/env python3
"""state_machine2 - Hierarchical state machine with guards and actions."""
import sys

class Transition:
    def __init__(self, target, guard=None, action=None):
        self.target = target
        self.guard = guard
        self.action = action

class State:
    def __init__(self, name, on_enter=None, on_exit=None, parent=None):
        self.name = name
        self.on_enter = on_enter
        self.on_exit = on_exit
        self.parent = parent
        self.transitions = {}
    def add_transition(self, event, target, guard=None, action=None):
        self.transitions[event] = Transition(target, guard, action)

class StateMachine:
    def __init__(self, states, initial):
        self.states = {s.name: s for s in states}
        self.current = self.states[initial]
        self.log = []
        if self.current.on_enter:
            self.current.on_enter()
    def send(self, event, context=None):
        state = self.current
        while state:
            if event in state.transitions:
                t = state.transitions[event]
                if t.guard and not t.guard(context):
                    return False
                if self.current.on_exit:
                    self.current.on_exit()
                if t.action:
                    t.action(context)
                old = self.current.name
                self.current = self.states[t.target]
                if self.current.on_enter:
                    self.current.on_enter()
                self.log.append({"from": old, "event": event, "to": self.current.name})
                return True
            state = self.states.get(state.parent) if state.parent else None
        return False
    @property
    def state(self):
        return self.current.name

def test():
    entered = []
    idle = State("idle", on_enter=lambda: entered.append("idle"))
    loading = State("loading", on_enter=lambda: entered.append("loading"))
    success = State("success", on_enter=lambda: entered.append("success"))
    error = State("error", on_enter=lambda: entered.append("error"))
    idle.add_transition("fetch", "loading")
    loading.add_transition("resolve", "success")
    loading.add_transition("reject", "error")
    error.add_transition("retry", "loading")
    success.add_transition("reset", "idle")
    sm = StateMachine([idle, loading, success, error], "idle")
    assert sm.state == "idle"
    sm.send("fetch")
    assert sm.state == "loading"
    sm.send("resolve")
    assert sm.state == "success"
    assert entered == ["idle", "loading", "success"]
    # guard
    loading2 = State("loading")
    loading2.add_transition("resolve", "success", guard=lambda ctx: ctx and ctx.get("valid"))
    sm2 = StateMachine([State("idle"), loading2, State("success")], "loading")
    assert not sm2.send("resolve", {"valid": False})
    assert sm2.send("resolve", {"valid": True})
    assert sm2.state == "success"
    print("OK: state_machine2")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test()
    else:
        print("Usage: state_machine2.py test")
