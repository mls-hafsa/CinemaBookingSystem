import httpx, os, subprocess, sys, time, tempfile

with tempfile.TemporaryDirectory(dir=".") as d:
    c = httpx.Client(base_url="http://127.0.0.1:8811/api/")
    for i in range(2):
        p = subprocess.Popen(
            [sys.executable, "run.py"],
            env=os.environ
            | dict(
                LUMI_PORT="8811",
                LUMI_BROWSER="0",
                LUMI_DB=os.path.abspath(d + "/check.db"),
            ),
        )
        try:
            for _ in range(100):
                try:
                    r = c.get("home")
                    break
                except httpx.TransportError:
                    time.sleep(0.2)
            data = r.json()
            if not i:
                assert c.get("/home").status_code == 200
                assert (
                    c.post(
                        "login",
                        json=dict(email="demo@lumi.kz", password="Cinema26demo"),
                    ).status_code
                    == 200
                )
                sid = data["sessions"][2]["id"]
                path = (
                    "bookings/"
                    + c.post("bookings", json=dict(sid=sid, seats=[5, 6])).json()["id"]
                )
                assert c.post(path + "/confirm").status_code == 200
                count = len(data["sessions"])
            else:
                assert len(data["sessions"]) == count
                assert c.get(path).json()["status"] == "confirmed"
                assert c.get("sessions/" + str(sid)).json()["taken"] == [5, 6]
                print("Restart OK")
        finally:
            p.terminate()
            p.wait()
