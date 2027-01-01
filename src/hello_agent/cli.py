import sys

from hello_agent.agent import run_agent


def main() -> None:
    prompt = " ".join(sys.argv[1:]).strip()
    if not prompt:
        print('Usage: hello-agent "<your bioinformatics question>"')
        raise SystemExit(1)
    print(run_agent(prompt))


if __name__ == "__main__":
    main()
