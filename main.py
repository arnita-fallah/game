from re import match
from unicodedata import name
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from time import perf_counter
from game_log import game_log
from engine import Question, Match, ROUNDS, TIME_LIMIT, BONUS, SCORE
from storage import Leaderboard, QuestionBank
import traceback


game_log.start()
logger = game_log.get()

console = Console()
try:
    questions = QuestionBank()
except Exception as e:
    tb = traceback.extract_tb(e.__traceback__)[-1]
    logger.exception(f"Error loading question bank at {tb.filename}:{tb.lineno}: {e}")
    console.print(f"Error loading question bank: {e}", style="red on white")
    exit(1)

def show_menu():
    while True:

        user_input = input(
            "Do you want to start the quiz?(yes/no) "
        ).strip().lower()

        if user_input == "yes":
            return True

        elif user_input == "no":

            console.print(
                "Exiting the quiz. Goodbye!",
                style="yellow on black"
            )

            return False

        else:

            console.print(
                "Invalid input. Please enter yes or no.",
                style="red on white"
            )

def play_quiz(match):

    while not match.is_over():

        question = match.start_round()

        console.print(
            Panel(
                f"[bold cyan]Round {match.rounds}[/bold cyan]\n\n"
                f"{question.text}",
                title="QUIZ GAME"
            )
        )

        for option in question.options:
            console.print(option)
        for player in match.players:

            console.print(
                f"\n[bold yellow]{player}'s turn[/bold yellow]"
            )

            start_time = perf_counter()

            user_answer = input("Your choice: ").strip().upper()

            elapsed = perf_counter() - start_time

            match.submit(player, user_answer, elapsed)
        results = match.results_round()
        
        for player in match.players:

            result = results[player]

            console.print(
                f"{player}: {result.status} | "
                f"Score: +{result.score}"
            )
        console.print("\n[bold cyan]Current Scores[/bold cyan]")

        for player in match.players:

            console.print(
                f"{player}: {match.score_of(player)}"
            )
def show_results(match):

    table = Table(title="FINAL RESULTS")

    table.add_column("Player", style="cyan")
    table.add_column("Score", justify="center")

    for player in match.players:

        table.add_row(
            player,
            str(match.score_of(player))
        )

    console.print(table)

    winner = match.winner()

    if winner is None:

        console.print(
            Panel(
                "[bold yellow]It's a Draw![/bold yellow]"
            )
        )

    else:

        console.print(
            Panel(
                f"[bold green]Winner: {winner}[/bold green]"
            )
        )
def hand_over(player):
    console.clear()
    console.print(
        f"\n[bold magenta]Hand over to {player}![/bold magenta]"
    )
    input(f"{player}, press Enter when ready...")
def ask(player, question, round_number):
    console.clear()
    console.print(
        Panel(
            f"[bold cyan]Round {round_number}[/bold cyan]\n\n"
            f"{question.text}",
            title="QUIZ GAME"
        )
    )
    for letter, option in zip("ABCD", question.options):
        console.print(f"{letter}: {option}")
    start_time = perf_counter()
    user_answer = input(f"\n{player}, your choice: ").strip().upper()
    elapsed = perf_counter() - start_time
    return user_answer, elapsed
def show_round_results(match, results, question):
    console.clear()
    console.print(
        Panel(
            f"[bold cyan]Round {match.rounds} Results[/bold cyan]\n\n"
            f"{question.text}",
            title="QUIZ GAME"
        )
    )
    for player in match.players:
        result = results[player]
        choice , elapsed = match.answer_of(player)
        
        if result.status == "correct":
            console.print(
                f"{player}: [bold green]{result.status}[/bold green] | "
                f"Score: +{result.score} | "
                f"Time: {elapsed:.2f}s"
            )
        elif result.status == "too_late":
            console.print(
                f"{player}: [bold yellow]{result.status}[/bold yellow] | "
                f"Score: +{result.score} | "
                f"Time: {elapsed:.2f}s"
            )
        elif result.status == "incorrect":
            console.print(
                f"{player}: [bold red]{result.status}[/bold red] | "
                f"Score: +{result.score} | "
                f"Time: {elapsed:.2f}s"
            )
    for player in match.players:
        console.print(
            f"{player}: Total Score: {match.score_of(player)}"
        )
        
    input(f"\n{player}, press Enter to continue to the next round...")

def show_final_results(match):
    console.clear()
    console.print(
        Panel(
            "[bold cyan]Final Results[/bold cyan]",
            title="QUIZ GAME"
        )
    )
    for player in match.players:
        console.print(
            f"{player}: Total Score: {match.score_of(player)}"
        )
    winner = match.winner()
    if winner is None:
        console.print(
            Panel(
                "[bold yellow]It's a Draw![/bold yellow]"
            )
        )
    else:
        console.print(
            Panel(
                f"[bold green]Winner: {winner}[/bold green]"
            )
        )
console.print("[bold cyan]Welcome to the Quiz Game![/bold cyan]\n")

def get_player_names():
    name1 = input("Enter name for Player 1: ").strip()
    name2 = input("Enter name for Player 2: ").strip()
    if name1 != name2 and name1 and name2:
        return name1, name2
    else:
        game_log.get().error("Player names must be different and cannot be empty!")
        console.print("[bold red]Player names must be different and cannot be empty![/bold red]")
        return get_player_names()

try:
    name1, name2 = get_player_names()
    match = Match([name1, name2], questions.pick(5))
    logger.info("Match started: %r vs %r (%d rounds)", name1, name2, ROUNDS)
    while not match.is_over():
        question = match.start_round()
        logger.info("Round %d started: %r", match.rounds, question.text)
        for player in match.players:
            hand_over(player)
            choice, elapsed = ask(player, question, match.rounds)
            match.submit(player, choice, elapsed)
        results = match.results_round()
        for player, result in results.items():
            choice, elapsed = match.answer_of(player)
            logger.info(
                "Round %d | player=%r | choice=%r | status=%s | time=%.2fs | score=+%d | total=%d",
                match.rounds,
                player,
                choice,
                result.status,
                elapsed,
                result.score,
                match.score_of(player),
            )
        show_round_results(match, results, question)

    winner = match.winner()
    score1 = match.score_of(name1)
    score2 = match.score_of(name2)
    logger.info("Final scores: %r=%d, %r=%d", name1, score1, name2, score2)
    if winner is None:
        logger.info("Match finished: draw")
    else:
        logger.info("Match finished: winner=%r", winner)
    show_final_results(match)
except (KeyboardInterrupt, EOFError):
    logger.info("Game interrupted by user")
    console.print("\n[bold yellow]Game cancelled. Goodbye![/bold yellow]")
    exit(0)
except ValueError as e:
    tb = traceback.extract_tb(e.__traceback__)[-1]
    logger.exception(f"Match error at {tb.filename}:{tb.lineno}: {e}")
    console.print(f"[bold red]Error: {e}[/bold red]")
    exit(1)
except Exception as e:
    tb = traceback.extract_tb(e.__traceback__)[-1]
    logger.exception(f"Unexpected error during match at {tb.filename}:{tb.lineno}: {e}")
    console.print(f"[bold red]Unexpected error: {e}[/bold red]")
    exit(1)

try:
    leaderboard = Leaderboard()
    leaderboard.record(winner, name1, name2, score1, score2)
    logger.info("Leaderboard updated")

    table = Table(title="LEADERBOARD")
    table.add_column("Player", style="cyan")
    table.add_column("Total Score", justify="right")
    table.add_column("Wins", justify="right")
    table.add_column("Draws", justify="right")
    for player, totals in leaderboard.top():
        table.add_row(
            Text(player), str(totals["score"]), str(totals["wins"]), str(totals["draws"])
        )
    console.print(table)
except (OSError, ValueError, KeyError) as e:
    tb = traceback.extract_tb(e.__traceback__)[-1]
    logger.exception(f"Error updating leaderboard at {tb.filename}:{tb.lineno}: {e}")
    console.print(f"[bold red]Could not load or save leaderboard: {e}[/bold red]")
