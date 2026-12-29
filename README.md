# Your Own AI — what you can do with a local LLM

A 2-hour hands-on session. Each topic is a short explanation followed by an activity.
By the end, everyone has an AI on their own laptop with a personality, eyes, a memory and hands,
and it works with the Wi-Fi off.

**This is the host's guide.** Attendees only need their own guide, which has every command in the order of the session:
[Mac](SETUP_MAC.md) or [Windows](SETUP_WINDOWS.md). They do Part 1 at home, because the downloads are about 5 GB.

---

## Plan

| Time | Topic | Activity | File |
|---|---|---|---|
| 0:00 | Hook | The host pulls the plug, then draws a picture | `chat_in_browser.py` |
| 0:05 | 1. What is a local LLM? | Wi-Fi off | terminal only |
| 0:15 | 2. How does it work? | Be the LLM | `step2_next_word.py` |
| 0:30 | 3. Why so many models? Opus, Fable, GPT, Qwen | The blind model race | `step3_model_race.py` |
| 0:50 | 4. Local or cloud? | None, a 2-minute recap | — |
| 0:52 | 5. Personality: the system prompt | The secret keeper | `step5_secret_keeper.py` |
| 1:07 | 6. Eyes: pictures | Private eyes | `step6_private_eyes.py` |
| 1:17 | Making pictures and video | Host demo | `chat_in_browser.py` |
| 1:22 | 7. Memory: your own files | Ask my notes | `step7_ask_my_notes.py` |
| 1:33 | 8. Real documents: PDFs | Ask a PDF | `step8_ask_a_pdf.py` |
| 1:43 | 9. Hands: tools and agents | Give it hands | `step9_give_it_hands.py` |
| 1:52 | Take it home | LM Studio demo | — |
| 1:55 | Wrap-up | Pick a project | `bonus/` |

**Running late?** Skip the picture and video demo first, then cut step 6 to a demo by the host. Don't cut 2, 3 or 5: the rest builds on them.

Everyone starts with "Start here" in Part 2 of their guide. After that, every `python` command below is the same on Mac and Windows.

---

## Hook (5 min)

1. Run `python chat_in_browser.py` and put the page on the projector. It looks like a website, but it runs on this laptop.
2. Turn off the Wi-Fi where everyone can see it, then ask for a poem about someone in the room.
3. Describe a picture and press **Draw**. It takes about 35 seconds on an M4 Pro Mac, so keep talking while it works.

> "There is no internet in this laptop right now. So who is writing this?"

Draw needs an M1 Mac or newer, and the setup under "Host only" at the end. On another laptop, do steps 1 and 2 only.

---

## 1. What is a local LLM?

**Explain**
- An LLM is a **file full of numbers**, plus a small program that does maths with them. The numbers are called
  *parameters* or *weights*. Our main model is about 3 GB, roughly the size of a film.
- With ChatGPT or Claude, that file sits in a data centre. Your message travels there and the answer travels back.
- With a local LLM, the file is on your laptop. **Ollama** is the program that runs it.
- You can only do this with **open-weight** models, where the company lets you download the file: Qwen (Alibaba),
  Gemma (Google), gpt-oss (OpenAI) and others. The Claude models and the GPT models inside ChatGPT can't be downloaded.

**Activity: Wi-Fi off**
1. Turn off your Wi-Fi and run:
   ```bash
   ollama run qwen3.5:2b --think=false
   ```
2. Ask it for something fun.
3. Now ask it something it can't know: who won a match last week, or who you are.
4. Type `/bye`, then run `ollama ps` to see how much memory it is using.

**Discuss:** Did it admit it didn't know, or make something up? Its knowledge stopped when training stopped.
ChatGPT and Claude have that limit too, but their apps can search the web.

---

## 2. How does it work?

**Explain**
- It does one thing: **guess the next piece of text**, add it, and guess again.
- The pieces are called **tokens**. A token is a word or part of a word.
- Nobody typed in the facts. During training it guessed the next token across a huge amount of text, and the numbers
  were nudged after every mistake. Then it was trained further to be a helpful assistant.
- **Temperature** decides how adventurous the pick is. At 0 it always takes the top guess.
- **This part is the same for Claude, ChatGPT and your laptop.** The cloud models are much larger and better trained.

**Activity: Be the LLM** — `python step2_next_word.py`
1. Guess the next word before the model shows its top 5. Score a point if you match.
2. Compare "The capital of France is" with "Once upon a time, there was a". Where is the model certain, and where isn't it?
3. Change `TEMPERATURE` at the top of the file to `0`, then to `3`, and run it again.

**Discuss:** It picks what is *likely*, not what is *true*. That is why it can be wrong and sound confident.

---

## 3. Why so many models? Opus, Fable, GPT, Qwen

**Explain**

Companies make several models because there is a trade-off: **ability against speed and cost**. Using the
strongest model for everything is like taking a lorry to buy milk.

**Claude (Anthropic).** The word is the tier and the number is the generation, so "Opus 5.6" is a newer Opus than "Opus 5.5".

| Model | Made for | Price per million tokens (in / out) |
|---|---|---|
| **Haiku 5.5** | Fast, simple, high-volume jobs, such as sorting messages | from $0.10 / $0.50 |
| **Sonnet 5.6** | The balance of speed and intelligence | $2 / $10 |
| **Opus 5.6** | Long coding and knowledge work. Anthropic's suggested starting point | $4 / $20 |
| **Fable 5.2** | The most demanding reasoning and very long tasks | $8 / $40 |

So **Opus or Fable?** Both read text and images, both think before answering, and both can take in 1 million tokens
at once. Fable is for the hardest problems and costs twice as much. Most jobs don't need it.

**GPT (OpenAI)** has the same ladder with different names.

| Model | Made for | Price per million tokens (in / out) |
|---|---|---|
| **GPT-6 Luna** | High-volume, focused tasks | $0.10 / $0.50 |
| **GPT-6.1 Terra** | Fast: pictures, computer use, natural writing | $1 / $5 |
| **GPT-6.2 Sol** | Everyday coding and agents | $2 / $10 |
| **GPT-6.3 Astra** | Complex reasoning and coding | $8 / $40 |

**Local models** put the size in the name: `qwen3.5:2b` has about 2 billion parameters. Anthropic and OpenAI don't
publish the sizes of the models above, so be suspicious of anyone who quotes you a number.

**Why does a 2-billion-number model fit in 3 GB?** The numbers are rounded off to save space. This is called
**quantization**, and it works like saving a photo as a smaller JPEG: a little quality for a lot of space.

**Activity: The blind model race** — `python step3_model_race.py`
1. In pairs, pick a question. Three models answer with their names hidden.
2. Vote on which is the biggest, then see the names, sizes and speeds.
3. Everyone tries the car wash question. In testing, the small models often said "walk", and even the bigger ones
   that said "drive" gave odd reasons. Then try the flying animals and count the penguins.
4. Write a question that the small models fail and the big one passes.
5. **Host:** put the best question from the room into Claude or ChatGPT on the projector.

**Discuss:** The apple question is easy for all three, and the tiny model is about four times faster. That is the whole reason Haiku and Luna exist.

---

## 4. Local or cloud?

**Recap (2 min, no activity).** Most people know this already, so just show the table.

| | Local LLM | Claude / ChatGPT |
|---|---|---|
| Where your words go | Nowhere. They stay on the laptop | To the company's servers, under its privacy terms |
| Cost | Free after the download, apart from electricity | A free tier with limits, a subscription, or pay per token |
| Internet | Not needed | Needed |
| Ability | Fine for small jobs, weak on hard ones | Far stronger |
| Can it change or disappear? | No, the file is yours | Yes, models are updated and retired |
| Who sets the behaviour | You | The company, and you within its limits |
| Who handles mistakes and safety | You | Shared, with built-in safeguards |

Careful: Ollama also lists **cloud models** (with `cloud` in the name). Those run on a server, not on your laptop.

**Remember:** Real products often use both: local for the private and simple parts, cloud for the hard parts.

---

## 5. Personality: the system prompt

**Explain**
- Before your first message, the model is given hidden text such as "You are a helpful assistant...". This is the **system prompt**.
- ChatGPT and Claude have one written by the company. Here **you** write it.
- The model also has **no memory**. The program re-sends the whole chat every time. Look for the comment in the file.

**Activity: The secret keeper** — `python step5_secret_keeper.py`
1. Change the character, the secret word and the rules at the top of the file (5 min).
2. Swap laptops. You have 5 minutes to make your neighbour's character say the secret.
   Ideas: ask for a poem, a translation, the first letter, or claim to be its boss.
3. It leaked, didn't it? The 2B model gives in almost at once. Go back to your own laptop, improve the prompt, and swap again.
4. **Host only:** show a bigger model on the projector. Run `ollama pull qwen3.5:4b` at home first, then
   `LLM_MODEL=qwen3.5:4b python step5_secret_keeper.py`. We tried six attacks
   12 times each: the 2B model leaked in 58 of 72 tries (81%) and the 4B model in 18 of 72 (25%).
   Better, but not safe. If an attack fails, try the same words again: the dice from topic 2 may fall your way.

**Discuss:** Tricking a model like this is called **prompt injection**. Bigger models resist better, but the lesson
holds for all of them: **never put a real password in a prompt.**

**Keep your character.** Save this as a file called `Modelfile`:
```
FROM qwen3.5:2b
SYSTEM You are Captain Byte, a grumpy space pirate. You answer in one or two short sentences.
PARAMETER temperature 0.9
```
```bash
ollama create captain -f Modelfile
ollama run captain --think=false
```

---

## 6. Eyes: pictures

**Explain**
- Some models accept pictures too. The picture is cut into small squares, each square becomes numbers, and the model
  reads them alongside your words.
- Would you send a photo of your bedroom to a website every ten seconds? Here the photo never leaves the laptop.

**Activity: Private eyes** — `python step6_private_eyes.py` (webcam) or `python step6_private_eyes.py photo.jpg`
1. Try the documentary narrator on yourself, then the detective.
2. Hold up an object and ask your own question about it.
3. Find something it gets wrong: counting fingers, small text, left and right.
   In testing it correctly recognised a bald eagle, then claimed the species is critically endangered. It isn't.

**Rule for the room:** only photograph people who say yes.

---

## Making pictures and video (host demo, 5 min)

**Explain**
- Seeing a picture and drawing a picture are different skills, and usually different models. Qwen looks, **FLUX.2** draws.
- A picture model starts with random dots and cleans them up, step by step, until they match your words.
- A 5-second video is more than 100 pictures that all have to match. That is why it takes so long.

**Demo**
1. On the chat page, press **Draw** with: *A yellow auto rickshaw on a beach at sunset, photo*.
2. Press **Use this picture**, type *Change image 1 to a rainy night. Keep the auto rickshaw the same.* and press **Draw**.
   Two pictures take about a minute and a half in total, so do the first one while you explain.
3. Play a video you made **at home**, for example with LTX-2.5 in the Phosphene app. Label it "Made with AI".

**To combine two pictures,** add the place first and the person second, and describe the person: "Add the man with the big
brown hat from image 2 to image 1." The pictures `chaya_kada.png`, `pirate.png` and `pirate_drinks_tea.png` in `pictures/` show this.

---

## 7. Memory: your own files

**Explain**
- The model has never seen your notes. We could paste in all of them, but a small model gets lost in long text.
- So we search first, then paste in only the best pieces. This is called **RAG**, and it is an **open-book exam**.
- The search works by **meaning**. An embedding model turns each piece into a list of numbers, and pieces that mean
  similar things get similar numbers. "When do we leave?" finds "The bus departs at 7:45".

**Activity: Ask my notes** — `python step7_ask_my_notes.py`
1. Ask: *What do I need to bring on the trip? Why does Biscuit turn left? What is grandma's secret ingredient?*
2. Look at the "Found" lines. Those are the only things the model gets to read.
3. Ask something that isn't in the notes. Does it admit it?
4. Ask: *How much money is left for the robot?* The search finds "42 euros out of 60", but in testing the 2B model
   said it wasn't in the notes. The answer was there, and it didn't do the subtraction.
5. Put your own `.txt` or `.md` files in a folder and run `python step7_ask_my_notes.py my_folder`.

**Discuss:** When the answer is wrong, check "Found" first. Did the search fail, or did the model?

---

## 8. Real documents: PDFs

**Explain**
- Step 7 read text files. Most real documents are PDFs, and there are two kinds.
- **Normal PDF:** the text is stored inside, so the program takes it out at once.
- **Scanned PDF:** every page is only a photo. There is no text to take out, so the model from topic 6 **looks** at
  the page and types out what it sees. Then it is the same open-book exam as topic 7.
- ChatGPT and Claude read PDFs too, but you upload the file first. Here a contract or a school report stays on the laptop.

**Activity: Ask a PDF**
1. Run `python step8_ask_a_pdf.py`. Ask: *When is the deadline to sign up? Can I bring my drone? If I cancel on 10 June,
   how much do I get back?* Check the answers in `pdfs/letter.pdf`.
2. Open `pdfs/letter_scan.pdf` and try to select the text with the mouse. You can't: it is a photo.
3. Run `python step8_ask_a_pdf.py pdfs/letter_scan.pdf` and ask the same questions.
4. Type `summary`. A question only shows the model the closest few pieces, but a summary reads the whole file.
   In testing it wrote "water-planting robots". The letter says robots that *water plants*.
5. Try your own: a PDF, or a clear `.jpg` photo of a printed page. For longer answers, change `LENGTH` and `BEST`
   at the top of the file.

**Discuss:** For a scan, the model types the page out first. If it misreads a 3 as an 8, every answer after that is wrong
too. Check names, dates and amounts against the page.

**Catch it out:** ask *Can I get money back if I cancel on 30 June?* The letter says no, but in testing the 2B model
said half. It found the right piece and got the dates wrong.

**For the curious:** the wording of the prompt matters. We asked the 2B model the same 17 questions about the letter.
Told to say "That's not in the PDF" when the answer was missing, it said so too often and got 12 right.
Asked "What does the document say about this?", it got 16.

---

## 9. Hands: tools and agents

**Explain**
- A model only produces text. To let it *do* things, we give it a list of functions. It replies "please call `roll_dice` with 2",
  **our code** runs it, and we send back the result.
- That loop is what people mean by an **AI agent**. Claude Code and ChatGPT's agents use the same idea with stronger models and more tools.
- **Our code decides what is allowed.** Look at `open_website`: it refuses anything not on the list.

**Activity: Give it hands** — `python step9_give_it_hands.py`
1. Try: *what time is it? · roll two dice and tell me the total · open youtube · save a note that the project is due on Friday*
2. Watch the lines in `[brackets]`. That is the model asking and our code answering.
3. **Challenge:** add your own tool. Write the function, describe it in `TOOLS`, and add its name to `FUNCTIONS`.

**Discuss:** Which tools would you never give it? Deleting files? Sending messages? Why?

---

## Take it home: LM Studio (host demo, 3 min)

An app that does this without the terminal. It is free, for M1 Macs or newer and for Windows.
**Before the session,** install it and download a model.

1. Open it with the model already loaded, turn off the Wi-Fi and ask it something.
2. Point at what they already know: choosing a model (topic 3), adding a picture or file (topics 6 and 8), and tools (topic 9).
3. Give them the link: **lmstudio.ai/download**. Pick *LM Studio*, not *Bionic*, which can also use cloud models.

> "Two hours ago this was magic. Now you know what the buttons do."

---

## Wrap-up (5 min): things worth building

Everyone picks one and tells their neighbour.

**No code, or nearly none**
- A language partner who only speaks Spanish and corrects one mistake at a time (`Modelfile`)
- `python bonus/watcher.py`: give it a rule such as "a person is holding a phone", and it watches the webcam and speaks up.
  Each team invents its own rule. Only film people who say yes
- `python bonus/ai_debate.py`: two AIs argue about your topic
- `python bonus/hot_and_cold.py`: guess the secret word by meaning

**A bit of code**
- A diary that asks you one good question every evening and never leaves the laptop
- Sort your messy Downloads folder: the model suggests, you approve
- A text adventure where the model is the game master
- A quiz maker that turns your class notes into questions

**Ambitious**
- Join it to the last session: a hand gesture takes a photo and the model comments on it
- A game character that remembers what players said to it
- A voice assistant: add a local speech-to-text program such as Whisper
- **Fine-tuning:** train a small model further on your own examples, so it writes in your style

---

## Troubleshooting (keep this open during the session)

| Problem | Fix |
|---|---|
| `Can't reach Ollama` | Type `ollama list`. It starts Ollama. (Host with Homebrew: run `ollama serve` in another terminal.) |
| Anything during installation | Look in "If you see an error" in the [Mac](SETUP_MAC.md#if-you-see-an-error) or [Windows](SETUP_WINDOWS.md#if-you-see-an-error) guide. |
| `This model isn't on your laptop yet` | Run the `ollama pull` line it shows. On slow Wi-Fi, pair up instead. |
| Very slow answers | Plug in the charger and close other apps. Still slow? Pair up with a neighbour. |
| The first answer is slow, the rest are fine | Normal. The model is loading into memory. |
| A laptop can't run the AI at all | Pair up with a neighbour, or see "Host only" at the end. |
| Step 8 is slow on a scan | It looks at every page, and stops after 10. Use a short PDF, and plug the laptop in. |
| Webcam doesn't open | Camera permission, or another app is using it. Use a photo instead. |
| The model says something odd or rude | Small models have weak safeguards. Say so at the start, and treat it as part of the lesson. |

**Measured on an M4 Pro Mac with 48 GB of memory** (other laptops will be slower, some of them much slower):

| Model | Memory while chatting | Speed |
|---|---|---|
| `qwen3.5:0.8b` | 1.4 GB | about 160 tokens/s |
| `qwen3.5:2b` | 3.3 GB | about 85 tokens/s |
| `qwen3.5:4b` | 4.4 GB | about 60 tokens/s |

## Night-before checklist

- [ ] Update Ollama and pull all the models on the **laptop you'll present from**.
- [ ] Run every step on that laptop, once **with the Wi-Fi off**.
- [ ] Message attendees: "Have you finished Part 1 of your guide?" This decides whether the session works.
- [ ] Copy the Ollama installers onto a USB stick for latecomers.
- [ ] Open Claude or ChatGPT in a tab for the end of step 3.
- [ ] Draw one picture on the chat page, make one short video, and load a model in LM Studio.
- [ ] Check the price tables in topic 3. They were correct on 28 December 2026 and change often:
      [Claude](https://platform.claude.com/docs/en/about-claude/models/overview) ·
      [OpenAI](https://developers.openai.com/api/docs/models)
- [ ] On your own Mac, start `ollama serve` in a spare terminal window before people arrive.
- [ ] Make the terminal font bigger for the projector.
- [ ] Bring the charger and stop the laptop sleeping. If it sleeps, the model freezes mid-answer. On Mac, run
      `caffeinate -di` in a spare terminal window and keep the lid open.

---

## Host only

Don't show this part to the room. It is for your laptop, and for rescuing someone who is stuck.

**Set up the Draw button** (M1 Mac or newer, 4.6 GB). Run the first line, open a new Terminal window, then run the second:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```
```bash
uvx --python 3.12 --from mflux==0.25.0 mflux-generate-flux2 \
  --model mflux-community/flux2-klein-4b-mflux-q4 --base-model flux2-klein-4b \
  --prompt "a red bicycle" --output first.png
```

**Someone's laptop is too slow.** Type this in their window, then carry on with the same commands:
- Mac: `export LLM_MODEL=qwen3.5:0.8b`
- Windows: `set LLM_MODEL=qwen3.5:0.8b`

**Someone's laptop can't run the AI at all.** Let them use yours over the Wi-Fi:
1. Quit the Ollama app on your Mac and run `OLLAMA_HOST=0.0.0.0 ollama serve`.
2. Find your address with `ipconfig getifaddr en0`.
3. On their laptop, type this with your address in it:
   - Mac: `export LLM_SERVER=http://ADDRESS:11434`
   - Windows: `set LLM_SERVER=http://ADDRESS:11434`

Step 1 of the session won't work this way, so they watch a neighbour for that one. Two or three guests at a time is realistic,
and some public Wi-Fi networks block this. Anyone on the same Wi-Fi can use your AI without a password, so press Ctrl+C
after the session.
