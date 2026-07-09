import typer

app = typer.Typer()


@app.command()
def init() -> None:
    typer.echo("FastAuth project initialized")


def main() -> None:
    app()
