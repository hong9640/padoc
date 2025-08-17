import sys
import time
import serial
from serial.tools import list_ports as lp

BAUD_RATE = 115200

def check_ports():
    ports = list(lp.comports())
    for p in ports:
        print(f"{p.device} - {p.description or ''}", flush=True)
    if not ports:
        print("No serial ports found", flush=True)
        sys.exit(1)
    return ports[0].device

def start_ultrasound(ser):
    ser.write(b'S')
    ser.flush()
    print("초음파 테스트 시작", flush=True)

def stop_ultrasound(ser):
    ser.write(b'E')
    ser.flush()
    print("초음파 테스트 끝", flush=True)

def main():
    port = check_ports()
    ser = serial.Serial(port, BAUD_RATE, timeout=0.1)
    time.sleep(2)
    running = False
    try:
        while True:
            cmd = sys.stdin.readline()
            if not cmd:
                # EOF: 상위 프로세스 종료
                break
            cmd = cmd.strip().lower()
            if cmd == "start":
                if not running:
                    start_ultrasound(ser)
                    running = True
                else:
                    print("이미 실행 중입니다.", flush=True)
            elif cmd == "stop":
                if running:
                    stop_ultrasound(ser)
                    running = False
                else:
                    print("이미 정지 상태입니다.", flush=True)
            elif cmd == "exit":
                if running:
                    stop_ultrasound(ser)
                break
            elif cmd:
                print(f"알 수 없는 명령: {cmd}", flush=True)
    finally:
        try:
            ser.close()
        except Exception:
            pass
        print("시리얼 포트 종료", flush=True)

if __name__ == "__main__":
    main()