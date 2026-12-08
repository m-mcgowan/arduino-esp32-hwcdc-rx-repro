#!/usr/bin/env python3
"""Host side: for each try, reset the board over USB, keep the port open (so the host polls it),
wait for the sketch to start, send SOH, and check that all three lines arrive.

    python host.py <port> [--tries 20]

Exit status 0 when every try got all three lines.
"""
import argparse
import sys
import time

import serial

BOOT_WAIT = 2.0   # seconds from reset release to SOH: the sketch is in loop() by then
READ_WAIT = 2.0   # seconds to collect the lines after SOH


def one_try(port):
    ser = serial.Serial(port, 115200, timeout=0.1, write_timeout=2)
    try:
        ser.dtr = False
        ser.rts = False
        time.sleep(0.1)
        ser.dtr = True
        ser.rts = True
        time.sleep(BOOT_WAIT)
        ser.reset_input_buffer()
        ser.write(b"\x01")
        buf = b""
        deadline = time.time() + READ_WAIT
        while time.time() < deadline:
            buf += ser.read(ser.in_waiting or 1)
        text = buf.decode(errors="replace")
        got = [k for k in ("LINE1", '"line2"', "LINE3") if k in text]
        return got, text
    finally:
        ser.reset_output_buffer()
        ser.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("port")
    ap.add_argument("--tries", type=int, default=20)
    a = ap.parse_args()
    passed = 0
    for n in range(1, a.tries + 1):
        try:
            got, text = one_try(a.port)
        except (serial.SerialException, OSError) as e:
            got, text = [], f"serial error: {e}"
            time.sleep(2)
        ok = len(got) == 3
        passed += ok
        print(f"try {n:2}: {'PASS' if ok else 'FAIL'} got {got}" + ("" if ok else f"\n    {text!r}"), flush=True)
    print(f"RESULT passed={passed}/{a.tries}")
    sys.exit(0 if passed == a.tries else 1)


if __name__ == "__main__":
    main()
