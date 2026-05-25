import time
import threading
import getpass
import click
import pyperclip

from storage import load_vault, save_vault, vault_exists
from generator import generate_password


def prompt_master(confirm: bool = False) -> str:
    """Prompt for master password, with optional confirmation."""
    password = getpass.getpass("Master password: ")
    if confirm:
        confirm_pw = getpass.getpass("Confirm master password: ")
        if password != confirm_pw:
            raise click.ClickException("Passwords do not match.")
    return password


def clear_clipboard_after(seconds: int) -> None:
    """Clear clipboard after a delay in a background thread."""
    def _clear():
        time.sleep(seconds)
        pyperclip.copy("")
    t = threading.Thread(target=_clear, daemon=True)
    t.start()


@click.group()
def cli():
    """CLI Password Vault — store passwords securely, offline."""
    pass


@cli.command()
def init():
    """Create a new vault with a master password."""
    if vault_exists():
        click.echo("A vault already exists. Use 'vault add' to add entries.")
        return
    master = prompt_master(confirm=True)
    save_vault({}, master)
    click.secho("Vault created successfully.", fg="green")


@cli.command()
@click.argument("name")
def add(name: str):
    """Add a new password entry (NAME is the service, e.g. 'github')."""
    if not vault_exists():
        raise click.ClickException("No vault found. Run 'vault init' first.")
    master = prompt_master()
    try:
        vault = load_vault(master)
    except ValueError as e:
        raise click.ClickException(str(e))

    if name in vault:
        if not click.confirm(f"'{name}' already exists. Overwrite?"):
            return

    username = click.prompt("Username / email")
    use_gen = click.confirm("Generate a strong password?", default=True)

    if use_gen:
        length = click.prompt("Password length", default=16, type=int)
        symbols = click.confirm("Include symbols?", default=True)
        password = generate_password(length, symbols)
        click.echo(f"Generated: {password}")
    else:
        password = getpass.getpass("Password: ")

    vault[name] = {"username": username, "password": password}
    save_vault(vault, master)
    click.secho(f"Entry '{name}' saved.", fg="green")


@cli.command()
@click.argument("name")
def get(name: str):
    """Retrieve a password and copy it to clipboard (clears after 30s)."""
    if not vault_exists():
        raise click.ClickException("No vault found. Run 'vault init' first.")
    master = prompt_master()
    try:
        vault = load_vault(master)
    except ValueError as e:
        raise click.ClickException(str(e))

    if name not in vault:
        raise click.ClickException(f"No entry found for '{name}'.")

    entry = vault[name]
    click.echo(f"Username : {entry['username']}")
    click.echo("Password : [copied to clipboard]")
    pyperclip.copy(entry["password"])
    clear_clipboard_after(30)
    click.secho("Clipboard will be cleared in 30 seconds.", fg="yellow")


@cli.command("list")
def list_entries():
    """List all saved service names and usernames."""
    if not vault_exists():
        raise click.ClickException("No vault found. Run 'vault init' first.")
    master = prompt_master()
    try:
        vault = load_vault(master)
    except ValueError as e:
        raise click.ClickException(str(e))

    if not vault:
        click.echo("Vault is empty.")
        return

    click.echo(f"\n{'Service':<20} {'Username'}")
    click.echo("-" * 40)
    for service, entry in sorted(vault.items()):
        click.echo(f"{service:<20} {entry['username']}")
    click.echo()


@cli.command()
@click.argument("name")
def delete(name: str):
    """Delete a password entry."""
    if not vault_exists():
        raise click.ClickException("No vault found. Run 'vault init' first.")
    master = prompt_master()
    try:
        vault = load_vault(master)
    except ValueError as e:
        raise click.ClickException(str(e))

    if name not in vault:
        raise click.ClickException(f"No entry found for '{name}'.")

    if click.confirm(f"Delete '{name}'?"):
        del vault[name]
        save_vault(vault, master)
        click.secho(f"Entry '{name}' deleted.", fg="green")


@cli.command()
@click.option("--length", default=16, help="Password length (default: 16)")
@click.option("--no-symbols", is_flag=True, help="Exclude special characters")
def generate(length: int, no_symbols: bool):
    """Generate a strong random password without saving it."""
    password = generate_password(length, use_symbols=not no_symbols)
    click.echo(f"Generated password: {password}")
    pyperclip.copy(password)
    click.secho("Copied to clipboard (clears in 30s).", fg="yellow")
    clear_clipboard_after(30)


if __name__ == "__main__":
    cli()
