from app.agent.orchestrator import AgentOrchestrator
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

console = Console()


def display_response(response: str):
    """Render Gemini's Markdown response in the terminal."""

    console.print(
        Panel(
            Markdown(str(response or "No response received.")),
            title="[bold green]Linux Administrator Assistant[/bold green]",
            border_style="green",
            padding=(1, 2),
        )
    )


def main():
    agent = AgentOrchestrator()
    session_id = "cli_session"

    # Create the session only once
    agent.create_session(session_id)

    console.print(
        Panel(
            "[bold cyan]Mini Linux Administrator V1[/bold cyan]\n"
            "[dim]Your personal Linux administration assistant[/dim]\n\n"
            "[yellow]Type 'exit' or 'quit' to terminate.[/yellow]",
            border_style="cyan",
            padding=(1, 2),
        )
    )

    while True:
        try:
            user_question = console.input(
                "\n[bold cyan]You:[/bold cyan] "
            ).strip()

            if not user_question:
                continue

            if user_question.lower() in ("exit", "quit"):
                console.print("\n[bold green]Goodbye, bro! 👋[/bold green]")
                break

            # Process the user request
            with console.status(
                "[bold yellow]Assistant is thinking...[/bold yellow]",
                spinner="dots",
            ):
                response = agent.run(
                    session_id=session_id,
                    user_question=user_question,
                )

            # Render the response
            display_response(response)

        except KeyboardInterrupt:
            console.print("\n[yellow]Application interrupted.[/yellow]")
            break

        except EOFError:
            console.print("\n[yellow]Input closed.[/yellow]")
            break

        except Exception as exc:
            console.print(
                f"\n[bold red]Error:[/bold red] {exc}"
            )


if __name__ == "__main__":
    main()