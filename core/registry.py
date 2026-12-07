from core.effects import Delay, Echo, Distortion, ByteReplace

EFFECTS = {
    "delay": {
        "class": Delay,
        "params": {
            "delay_samples": {"min": 0, "max": 20000, "default": 300, "type": "int"},
            "feedback": {"min": 0.0, "max": 0.95, "default": 0.5, "type": "float"},
            "mix": {"min": 0.0, "max": 1.0, "default": 1.0, "type": "float"},
        },
    },
    "echo": {
        "class": Echo,
        "params": {
            "delay_samples": {"min": 1, "max": 20000, "default": 3000, "type": "int"},
            "decay": {"min": 0.0, "max": 0.95, "default": 0.3, "type": "float"},
            "num_echoes": {"min": 1, "max": 20, "default": 10, "type": "int"},
            "mix": {"min": 0.0, "max": 1.0, "default": 1.0, "type": "float"},
        },
    },

    "byte_replace": {
        "class": ByteReplace,
        "params": {
            "seed": {"min": 0, "max": 9999, "default": 1, "type": "int"},
            "pairs": {"min": 1, "max": 32, "default": 4, "type": "int"},
            "chance": {"min": 0.0, "max": 1.0, "default": 1.0, "type": "float"},
            "mix": {"min": 0.0, "max": 1.0, "default": 1.0, "type": "float"},
        },
    },

    "distortion": {
        "class": Distortion,
        "params": {
            "gain": {"min": 0.1, "max": 50.0, "default": 3.0, "type": "float"},
            "blend": {"min": 0.0, "max": 1.0, "default": 0.5, "type": "float"},
            "mix": {"min": 0.0, "max": 1.0, "default": 1.0, "type": "float"},
        },
    },
}