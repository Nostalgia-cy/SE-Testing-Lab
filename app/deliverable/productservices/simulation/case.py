"""Fixed-topology radial AC power flow."""

import json
import math

import pandapower as pp
from pandapower.auxiliary import LoadflowNotConverged

THREE_ID = "three-bus-20kv-v1"
CASE_ID = "two-bus-20kv-v1"


class InvalidLoadFactor(ValueError):
    """The requested multiplier is outside the supported domain."""


def build_network(load_factor=1.0):
    net = pp.create_empty_network(name=CASE_ID, f_hz=50, sn_mva=1)
    slack = pp.create_bus(net, vn_kv=20, name="BUS-SLACK")
    load = pp.create_bus(net, vn_kv=20, name="BUS-LOAD")
    pp.create_ext_grid(net, slack, vm_pu=1.0, va_degree=0)
    pp.create_line_from_parameters(
        net, slack, load, name="LINE-1", length_km=1, r_ohm_per_km=0.2,
        x_ohm_per_km=0.4, c_nf_per_km=0, g_us_per_km=0, max_i_ka=0.1,
    )
    pp.create_load(net, load, p_mw=1.0, q_mvar=0.3, scaling=load_factor)
    return net


def finite_value(value):
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("Power-flow calculation returned a non-finite value")
    return result


def solve_case(load_factor=1.0):
    if type(load_factor) not in (int, float) or not 0.5 <= load_factor <= 1.5:
        raise InvalidLoadFactor
    return solve_network(build_network(load_factor))


class InvalidLoads(ValueError):
    """Invalid pair of independently specified constant-power loads."""


def solve_three(loads):
    if not isinstance(loads, list) or len(loads) != 2:
        raise InvalidLoads
    powers = {}
    for item in loads:
        if not isinstance(item, dict) or item.keys() != {"busId", "pMw", "qMvar"}:
            raise InvalidLoads
        name, p, q = item["busId"], item["pMw"], item["qMvar"]
        if name not in ("BUS-A", "BUS-B") or name in powers:
            raise InvalidLoads
        if (type(p) not in (int, float) or not 0 <= p <= 2 or
                type(q) not in (int, float) or not 0 <= q <= .6):
            raise InvalidLoads
        powers[name] = p, q

    net = pp.create_empty_network(name=THREE_ID, f_hz=50, sn_mva=1)
    previous = pp.create_bus(net, vn_kv=20, name="BUS-SLACK")
    pp.create_ext_grid(net, previous, vm_pu=1., va_degree=0)
    for index, name in enumerate(("BUS-A", "BUS-B"), 1):
        bus = pp.create_bus(net, vn_kv=20, name=name)
        pp.create_line_from_parameters(
            net, previous, bus, name=f"LINE-{index}", length_km=1,
            r_ohm_per_km=.2, x_ohm_per_km=.4, c_nf_per_km=0,
            g_us_per_km=0, max_i_ka=.1,
        )
        p, q = powers[name]
        pp.create_load(net, bus, p_mw=p, q_mvar=q)
        previous = bus
    return solve_network(net)


def solve_network(net):
    pp.runpp(net, algorithm="nr", init="flat", tolerance_mva=1e-10, numba=False)
    if not net.converged:
        raise LoadflowNotConverged("Fixed case did not converge")

    return {
        "caseId": net.name,
        "converged": True,
        "buses": [
            {"id": name, "voltagePu": finite_value(net.res_bus.at[index, "vm_pu"])}
            for index, name in net.bus["name"].items()
        ],
        "lines": [
            {"id": name, "loadingPercent": finite_value(net.res_line.at[index, "loading_percent"])}
            for index, name in net.line["name"].items()
        ],
    }


if __name__ == "__main__":
    print(json.dumps(solve_case(), allow_nan=False, indent=2))
