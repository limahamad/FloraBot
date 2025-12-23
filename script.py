import subprocess
import time
import argparse

parser = argparse.ArgumentParser()

parser.add_argument("--docker-image", required=True)
parser.add_argument("--container-name", required=True)

parser.add_argument("--script1", required=True)
parser.add_argument("--venv1", required=True)

parser.add_argument("--script2", required=True)
parser.add_argument("--venv2", required=True)

parser.add_argument("--script3", required=True)
parser.add_argument("--venv3", required=True)

parser.add_argument("--script4", required=True)
parser.add_argument("--venv4", required=True)

parser.add_argument("--script5", required=True)
parser.add_argument("--venv5", required=True)

parser.add_argument("--script6", required=True)
parser.add_argument("--venv6", required=True)

parser.add_argument("--script7", required=True)
parser.add_argument("--venv7", required=True)

args = parser.parse_args()

print("Starting Docker container...")
subprocess.run([
    "docker", "run", "-dit",
    "--name", args.container_name,
    args.docker_image
])

time.sleep(5)

subprocess.run([
    "docker", "exec",
    args.container_name,
    "/opt/gym_dssat_pdi/bin/python3.9",
    "shared/run_env.py"
])

print("Stopping and removing Docker container...")
subprocess.run(["docker", "stop", args.container_name])
subprocess.run(["docker", "rm", args.container_name])
print("All tasks completed.")

subprocess.run([args.venv5, args.script5])
subprocess.run([args.venv1, args.script1])
subprocess.run([args.venv2, args.script2])
subprocess.run([args.venv3, args.script3])
subprocess.run([args.venv4, args.script4])
subprocess.run([args.venv6, args.script6])
subprocess.run([args.venv7, args.script7])


# python run_pipeline.py \
#   --docker-image dizzathacked \
#   --container-name dizzathacked \
#   --script1 segmentation.py --venv1 python \
#   --script2 lime_script.py --venv2 python \
#   --script3 florance2.py --venv3 python \
#   --script4 main.py --venv4 python \
#   --script5 yolo_maize.py --venv5 python \
#   --script6 robot_server.py --venv6 python \
#   --script7 send_image.py --venv7 python
