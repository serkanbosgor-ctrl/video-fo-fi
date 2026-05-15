from rich.console import Console
from rich.theme import Theme

theme = Theme({'info':'cyan','success':'bold green','warning':'yellow','error':'bold red','scene':'magenta','cut':'bold cyan'})
console = Console(theme=theme)

def log(msg, level='info'):
    console.print(f'[{level}]{msg}[/{level}]')
