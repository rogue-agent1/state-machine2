#!/usr/bin/env python3
"""Finite state machine with guards and actions."""

class Transition:
    def __init__(self, event, target, guard=None, action=None):
        self.event = event; self.target = target
        self.guard = guard; self.action = action

class StateMachine:
    def __init__(self, initial):
        self.state = initial
        self._transitions = {}
        self._on_enter = {}; self._on_exit = {}
        self.history = [initial]

    def add_transition(self, source, event, target, guard=None, action=None):
        self._transitions.setdefault(source, []).append(
            Transition(event, target, guard, action))
        return self

    def on_enter(self, state, callback):
        self._on_enter[state] = callback; return self

    def on_exit(self, state, callback):
        self._on_exit[state] = callback; return self

    def send(self, event, **context):
        transitions = self._transitions.get(self.state, [])
        for t in transitions:
            if t.event == event:
                if t.guard and not t.guard(context):
                    continue
                old = self.state
                if old in self._on_exit:
                    self._on_exit[old](context)
                if t.action:
                    t.action(context)
                self.state = t.target
                self.history.append(self.state)
                if self.state in self._on_enter:
                    self._on_enter[self.state](context)
                return True
        return False

    def can(self, event):
        return any(t.event == event for t in self._transitions.get(self.state, []))

    def available_events(self):
        return list(set(t.event for t in self._transitions.get(self.state, [])))

if __name__ == "__main__":
    sm = StateMachine("idle")
    sm.add_transition("idle", "start", "running")
    sm.add_transition("running", "pause", "paused")
    sm.add_transition("paused", "resume", "running")
    sm.add_transition("running", "stop", "idle")
    sm.send("start"); sm.send("pause"); sm.send("resume")
    print(f"State: {sm.state}, History: {sm.history}")

def test():
    sm = StateMachine("locked")
    log = []
    sm.add_transition("locked", "coin", "unlocked", action=lambda c: log.append("paid"))
    sm.add_transition("unlocked", "push", "locked", action=lambda c: log.append("entered"))
    sm.add_transition("locked", "push", "locked")
    assert sm.state == "locked"
    sm.send("push")
    assert sm.state == "locked"  # push on locked = no change (stays locked)
    sm.send("coin")
    assert sm.state == "unlocked"
    assert "paid" in log
    sm.send("push")
    assert sm.state == "locked"
    assert "entered" in log
    assert sm.history == ["locked", "locked", "unlocked", "locked"]
    # Guards
    sm2 = StateMachine("off")
    sm2.add_transition("off", "toggle", "on", guard=lambda c: c.get("power", False))
    sm2.add_transition("off", "toggle", "off")  # fallback
    sm2.send("toggle")  # no power, guard fails, fallback keeps "off"
    assert sm2.state == "off"
    sm2.send("toggle", power=True)
    assert sm2.state == "on"
    # Available events
    assert sm.can("coin")
    assert "coin" in sm.available_events()
    print("  state_machine2: ALL TESTS PASSED")
