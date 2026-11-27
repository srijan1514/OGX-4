from enum import Enum
from typing import Set, Dict
from fastapi import HTTPException, status

class AgentExecutionState(str, Enum):
    CREATED = "CREATED"
    PLANNING = "PLANNING"
    READY = "READY"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    INTERRUPTED = "INTERRUPTED"
    FAILED = "FAILED"
    COMPLETED = "COMPLETED"
    ROLLING_BACK = "ROLLING_BACK"

# Enforce strict valid state transition rules
VALID_TRANSITIONS: Dict[AgentExecutionState, Set[AgentExecutionState]] = {
    AgentExecutionState.CREATED: {
        AgentExecutionState.PLANNING,
        AgentExecutionState.FAILED,
    },
    AgentExecutionState.PLANNING: {
        AgentExecutionState.READY,
        AgentExecutionState.RUNNING,
        AgentExecutionState.FAILED,
        AgentExecutionState.INTERRUPTED,
    },
    AgentExecutionState.READY: {
        AgentExecutionState.RUNNING,
        AgentExecutionState.PLANNING,
        AgentExecutionState.INTERRUPTED,
    },
    AgentExecutionState.RUNNING: {
        AgentExecutionState.PAUSED,
        AgentExecutionState.AWAITING_APPROVAL,
        AgentExecutionState.INTERRUPTED,
        AgentExecutionState.COMPLETED,
        AgentExecutionState.FAILED,
        AgentExecutionState.ROLLING_BACK,
    },
    AgentExecutionState.PAUSED: {
        AgentExecutionState.RUNNING,
        AgentExecutionState.AWAITING_APPROVAL,
        AgentExecutionState.INTERRUPTED,
        AgentExecutionState.PLANNING,
        AgentExecutionState.ROLLING_BACK,
    },
    AgentExecutionState.AWAITING_APPROVAL: {
        AgentExecutionState.RUNNING,
        AgentExecutionState.PAUSED,
        AgentExecutionState.INTERRUPTED,
        AgentExecutionState.PLANNING,
        AgentExecutionState.ROLLING_BACK,
    },
    AgentExecutionState.INTERRUPTED: {
        AgentExecutionState.RUNNING,
        AgentExecutionState.PAUSED,
        AgentExecutionState.READY,
        AgentExecutionState.PLANNING,
        AgentExecutionState.ROLLING_BACK,
    },
    AgentExecutionState.ROLLING_BACK: {
        AgentExecutionState.READY,
        AgentExecutionState.PAUSED,
        AgentExecutionState.RUNNING,
        AgentExecutionState.FAILED,
    },
    AgentExecutionState.COMPLETED: {
        AgentExecutionState.PLANNING,
        AgentExecutionState.ROLLING_BACK,
    },
    AgentExecutionState.FAILED: {
        AgentExecutionState.PLANNING,
        AgentExecutionState.ROLLING_BACK,
        AgentExecutionState.READY,
    },
}

def validate_state_transition(from_state: str, to_state: str) -> bool:
    try:
        source = AgentExecutionState(from_state)
        target = AgentExecutionState(to_state)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown execution state transition: {from_state} -> {to_state}",
        )
    
    allowed = VALID_TRANSITIONS.get(source, set())
    if target not in allowed and target != source:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid state transition: Cannot transition from {source.value} to {target.value}. Allowed: {[s.value for s in allowed]}",
        )
    return True
