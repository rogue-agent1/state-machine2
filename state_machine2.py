#!/usr/bin/env python3
"""Hierarchical state machine with history and guards."""
import sys

class State:
    def __init__(self, name, parent=None):
        self.name = name
        self.parent = parent
        self.children = {}
        self.on_enter = self.on_exit = None
        if parent: parent.children[name] = self
    def path(self):
        p = []
        s = self
        while s:
            p.append(s.name)
            s = s.parent
        return list(reversed(p))

class HSM:
    def __init__(self):
        self.states = {}
        self.transitions = {}
        self.current = None
        self.history = []
    def add_state(self, name, parent=None):
        p = self.states.get(parent)
        s = State(name, p)
        self.states[name] = s
        return s
    def add_transition(self, src, event, dst, guard=None):
        self.transitions[(src, event)] = (dst, guard)
    def set_state(self, name):
        if self.current and self.current.on_exit:
            self.current.on_exit()
        self.current = self.states[name]
        self.history.append(name)
        if self.current.on_enter:
            self.current.on_enter()
    def send(self, event):
        s = self.current
        while s:
            key = (s.name, event)
            if key in self.transitions:
                dst, guard = self.transitions[key]
                if guard is None or guard():
                    self.set_state(dst)
                    return True
            s = s.parent
        return False

def test():
    hsm = HSM()
    hsm.add_state("root")
    hsm.add_state("on", "root")
    hsm.add_state("off", "root")
    hsm.add_state("active", "on")
    hsm.add_state("idle", "on")
    hsm.add_transition("off", "power", "idle")
    hsm.add_transition("idle", "work", "active")
    hsm.add_transition("active", "done", "idle")
    hsm.add_transition("on", "power", "off")
    hsm.set_state("off")
    assert hsm.current.name == "off"
    hsm.send("power")
    assert hsm.current.name == "idle"
    hsm.send("work")
    assert hsm.current.name == "active"
    hsm.send("power")  # handled by parent "on"
    assert hsm.current.name == "off"
    assert hsm.history == ["off", "idle", "active", "off"]
    print("  state_machine2: ALL TESTS PASSED")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test": test()
    else: print("Hierarchical state machine")
