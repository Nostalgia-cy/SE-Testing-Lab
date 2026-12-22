import pathlib, subprocess, sys, platform
for suite in sys.argv[2:]:
    cmd = [sys.executable, "-B", "-m", "unittest", "discover", "-s",
           "app/deliverable/productservices/simulation/tests/" + suite, "-v"]
    run = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log = platform.python_version() + " python " + " ".join(cmd[1:]) + "\n"
    log += run.stdout.replace(b"\r\n", b"\n").decode(errors="replace").replace(str(pathlib.Path.cwd()), ".")
    log += f"\nexit={run.returncode}\n"
    pathlib.Path(__file__).with_name(sys.argv[1]+"-"+suite+".txt").write_text(log, encoding="utf8")
    print(log[-180:])
    if run.returncode:
        sys.exit(run.returncode)
