from enum import Enum


class RobotState(str, Enum):
    DISCONNECTED = "DISCONNECTED"
    BOOT = "BOOT"
    SELF_CHECK = "SELF_CHECK"
    IDLE = "IDLE"
    HOMING = "HOMING"
    HOMED = "HOMED"
    READY = "READY"
    MANUAL_JOG = "MANUAL_JOG"
    RUNNING = "RUNNING"
    HOLDING = "HOLDING"
    PAUSED = "PAUSED"
    FAULT = "FAULT"
    ESTOP = "ESTOP"
    SHUTDOWN = "SHUTDOWN"
    UNKNOWN = "UNKNOWN"


def normalize_state(value) -> RobotState:
    if isinstance(value, RobotState):
        return value
    if value is None:
        return RobotState.UNKNOWN
    try:
        return RobotState(str(value).upper())
    except ValueError:
        return RobotState.UNKNOWN


def state_style(state: RobotState) -> str:
    state = normalize_state(state)
    colors = {
        RobotState.DISCONNECTED: ("#c2ccd8", "#252d38"),
        RobotState.BOOT: ("#d7e8ff", "#16324f"),
        RobotState.SELF_CHECK: ("#d7e8ff", "#16324f"),
        RobotState.IDLE: ("#e8edf2", "#263241"),
        RobotState.HOMING: ("#d7e8ff", "#16456e"),
        RobotState.HOMED: ("#d8fddf", "#175331"),
        RobotState.READY: ("#b9ffd6", "#173f2a"),
        RobotState.RUNNING: ("#d7e8ff", "#16456e"),
        RobotState.MANUAL_JOG: ("#d7e8ff", "#16456e"),
        RobotState.HOLDING: ("#fff0b8", "#5a4700"),
        RobotState.FAULT: ("#ffd5d5", "#6b1d1d"),
        RobotState.ESTOP: ("#ffffff", "#b00020"),
    }
    fg, bg = colors.get(state, ("#e8edf2", "#263241"))
    weight = "bold" if state in (RobotState.ESTOP, RobotState.FAULT, RobotState.READY, RobotState.RUNNING) else "600"
    return f"QLabel {{ color: {fg}; background: {bg}; font-weight: {weight}; padding: 8px; border-radius: 6px; }}"


def capabilities(state: RobotState, connected: bool) -> dict:
    state = normalize_state(state)
    caps = {k: False for k in [
        "get_status", "arm", "disarm", "home", "pretension", "calibrate",
        "jog", "jog_stop", "move_pose", "hold", "stop", "estop", "clear_fault"
    ]}
    if not connected or state == RobotState.DISCONNECTED:
        return caps
    caps["get_status"] = True
    # STOP and software ESTOP stay available whenever connected. The MCU/hardware
    # remain the real safety authority and must decide the actual safe action.
    caps["estop"] = True
    caps["stop"] = True
    if state in (RobotState.BOOT, RobotState.SELF_CHECK):
        return caps
    if state == RobotState.IDLE:
        caps.update(home=True, pretension=True, arm=True, disarm=True)
    elif state == RobotState.HOMED:
        caps.update(pretension=True, calibrate=True, arm=True, disarm=True, jog=True, move_pose=True, hold=True)
    elif state == RobotState.READY:
        caps.update(pretension=True, jog=True, move_pose=True, hold=True, stop=True)
    elif state == RobotState.MANUAL_JOG:
        caps.update(jog_stop=True, stop=True)
    elif state == RobotState.RUNNING:
        caps.update(stop=True, hold=True)
    elif state == RobotState.HOLDING:
        caps.update(pretension=True, jog=True, move_pose=True, stop=True)
    elif state == RobotState.FAULT:
        caps.update(clear_fault=True)
    elif state == RobotState.ESTOP:
        caps.update(clear_fault=True)
    return caps
