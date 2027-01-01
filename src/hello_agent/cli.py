from hello_agent.agent import run_agent


def main() -> None:
    prompt = (
        "A breast cancer sample has log2 expression values ESR1=2.0, PGR=1.8, ERBB2=3.1, and MKI67=9.9. "
        "Predict its TCGA molecular subtype and check our local RAG database for relevant context."
    )
    print(run_agent(prompt))


if __name__ == "__main__":
    main()
