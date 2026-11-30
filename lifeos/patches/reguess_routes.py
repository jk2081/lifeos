"""Issue 179: the questions "Who needs to act?" still pending from the re-sort get the better guess (Them for a task the owner asked for, Me when the sender
asks him, No one only when he was clearly copied, nothing when unsure). Safe to run again: a question that already has its suggestion is left as it is."""
from lifeos.brain import asks


def execute():
	asks.reguess()
