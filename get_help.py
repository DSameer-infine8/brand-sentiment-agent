import subprocess
result = subprocess.run(["uv", "run", "adk", "web", "--help"], capture_output=True, text=True)
with open("help.txt", "w") as f:
    f.write(result.stdout)
    f.write(result.stderr)
