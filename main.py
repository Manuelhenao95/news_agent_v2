import asyncio
import sys
from agent import run_query


async def main() -> None:
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
    else:
        print("Sherlock Ohms — Investigador de Estado del Arte en IA")
        print("=" * 54)
        query = input("Query: ").strip()
        if not query:
            print("Sin query. Saliendo.")
            return

    print(f"\nInvestigando: {query}\n")
    response = await run_query(query)
    print(response)


if __name__ == "__main__":
    asyncio.run(main())
