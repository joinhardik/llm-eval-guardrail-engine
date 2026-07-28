from asyncio import subprocess
import subprocess
import sys

def main() -> None:
    """ Pipeline runner orchestration verifications steps and DAG metrics """
    print("Running Asynchronous LLM Evaluation Engine...")


    res = subprocess.run(["dvc", "repo"], capture_output=True, text=True)
    print(res.stdout)
    
    if res.returncode !=0:
        print("Pipeline Failed:\n {res.stderr}")
        sys.exit(1)


    print("\n Regression Metrics Report:")
    metrics = subprocess.run(["dvc","metrics", "show"], capture_output=True, text=True)
    print(metrics.stdout)

if __name__ == "__main__":
    main() 
