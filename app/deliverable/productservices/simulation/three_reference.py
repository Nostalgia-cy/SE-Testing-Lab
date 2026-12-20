"""Independent radial backward/forward sweep in line-line kV and MVA."""
import math

SAMPLES = {
    "default": (1, .3, 1, .3), "zero": (0, 0, 0, 0),
    "tail_off": (1, .3, 0, 0), "P": (1, .3, 1.5, .3),
    "Q": (1, .3, 1, .5), "both": (.4, .6, 2, .1),
    "maximum": (2, .6, 2, .6),
}


def request_for(pa, qa, pb, qb):
    return {"caseId": "three-bus-20kv-v1", "loads": [
        {"busId": "BUS-A", "pMw": pa, "qMvar": qa},
        {"busId": "BUS-B", "pMw": pb, "qMvar": qb},
    ]}


def reference(pa, qa, pb, qb):
    # Currents below are sqrt(3) times phase current in kA.
    a = b = 20
    z = complex(.2, .4)
    for _ in range(100):
        i2 = (complex(pb, qb) / b).conjugate()
        i1 = i2 + (complex(pa, qa) / a).conjugate()
        u = 20 - z * i1
        v = u - z * i2
        if max(abs(u - a), abs(v - b)) < 1e-13:
            scale = 100 / (.1 * math.sqrt(3))
            return {"BUS-SLACK": 1., "BUS-A": abs(u)/20, "BUS-B": abs(v)/20,
                    "LINE-1": abs(i1)*scale, "LINE-2": abs(i2)*scale}
        a, b = u, v
    raise ArithmeticError("Sweep did not converge")


if __name__ == "__main__":
    import json
    print(json.dumps({k: reference(*v) for k, v in SAMPLES.items()}, indent=2))
