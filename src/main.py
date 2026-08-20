import asyncio
import re

from microsoft_teams.api import MessageActivity, TypingActivityInput
from microsoft_teams.apps import ActivityContext, App

from src.agents.graph import run_agent_workflow

app = App(skip_auth=True)


@app.on_message_pattern(re.compile(r"hello|hi|greetings"))
async def handle_greeting(ctx: ActivityContext[MessageActivity]) -> None:
    """Handle greeting messages."""
    await ctx.send("Hello! How can I assist you today?")


@app.on_message
async def handle_message(ctx: ActivityContext[MessageActivity]):
    """Handle message activities using the finance multi-agent workflow."""
    await ctx.reply(TypingActivityInput())

    message_text = (ctx.activity.text or "").strip()
    # print the name of whos sending the message
    print(f"User: {ctx.activity.from_}")
    if not message_text:
        await ctx.send("Please send a message so I can route it to the appropriate agent.")
        return

    try:
        response = run_agent_workflow(message_text)
        answer = response.get("last_response", "Sem resposta.")
    except Exception as e:
        print(e)
        answer = "Erro ao processar mensagem."
    await ctx.send(answer)


def main() -> None:
    asyncio.run(app.start(), debug=True)


if __name__ == "__main__":
    main()
