# A reMarkable workflow for Claude Code

I edit paper drafts by hand on a reMarkable Paper Pro, and Claude Code reads my
handwriting and proposes the edits in the source files. This repository holds
the tools and instructions that make that loop work.

## The loop

1. Claude builds a PDF of a draft and sends it to the tablet.
2. I mark it up by hand.
3. Claude fetches the marked copy, reads only the pages that carry ink, and
   lists every edit back to me.
4. I confirm, and Claude makes the edits in the source.

Each step is one command. The tools are small and do three things that turned
out to matter.

- **Ink is protected.** A send never replaces a document already on the device,
  since that would discard the handwriting on it.
- **Type is darkened.** Thin type has low contrast on e-ink. Every PDF gets a
  0.2 point outline on each glyph before it is sent. Pages, margins, and
  pagination are untouched.
- **Only inked pages are read.** A fetch writes one PNG for each page that
  carries handwriting. Reading three page images costs far less than reading a
  40-page PDF, and the model is not distracted by clean pages.

## What is here

| Path | What it does |
|---|---|
| `tools/remarkable` | `send`, `fetch`, and `ls`. The only command you call. |
| `tools/pdf_eink.py` | Darkens the type in a PDF. Called by `send`. |
| `tools/ink_color.py` | Restores pen colors in a fetched PDF. Called by `fetch`. |
| `rules/remarkable-conventions.md` | A rule file for Claude Code. Document classes, margins, ink colors, and how to read markup. |
| `skills/remarkable/SKILL.md` | A Claude Code skill that teaches a session the loop. |

## Setup

You need a reMarkable with cloud sync turned on, Python 3.8 or later, and three
dependencies.

1. **rmapi.** Install the ddvk fork from <https://github.com/ddvk/rmapi/releases>
   and put it on your `PATH`. Run `rmapi ls` once in a terminal. It asks for a
   one-time code from <https://my.remarkable.com/device/desktop/connect>.
2. **pikepdf.** `pip install pikepdf`
3. **poppler,** for `pdftoppm`. On macOS, `brew install poppler`.

Then clone this repository and put the command on your `PATH`.

```
git clone https://github.com/noeldjohnson/remarkable_workflow_public.git
ln -s "$PWD/remarkable_workflow_public/tools/remarkable" ~/.local/bin/remarkable
remarkable ls
```

To use it from Claude Code, copy the rule and the skill into a project.

```
cp rules/remarkable-conventions.md  <your project>/.claude/rules/
cp -r skills/remarkable             <your project>/.claude/skills/
```

Edit the rule to fit how you work. The folder names, the margin, and the ink
colors are my choices and are easy to change.

### Settings

All three are optional environment variables.

| Variable | Default | Meaning |
|---|---|---|
| `RMAPI` | the `rmapi` on `PATH` | Path to rmapi |
| `REMARKABLE_OUT` | `~/reMarkable/annotated` | Where fetched copies are saved |
| `REMARKABLE_STATE` | `~/.remarkable-workflow` | Where the send ledger is kept |

## Use

```
remarkable send draft.pdf --folder "Drafts/To Edit" --name "Paper section 3 2026-12-28"
remarkable fetch "Paper section 3 2026-12-28"
remarkable ls "Drafts/To Edit"
```

`send` prints where the document went and whether the type was darkened. Pass
`--no-darken` for a scanned PDF, whose pages are images.

`fetch` prints the pages that carry ink and the path of each page image.

```
FETCHED. Drafts/To Edit/Paper section 3 2026-12-28
source   /path/to/draft.pdf
saved    ~/reMarkable/annotated/Paper section 3 2026-12-28 annotated 2026-12-29.pdf
color    ~/reMarkable/annotated/Paper section 3 2026-12-28 annotated 2026-12-29 color.pdf
         212 strokes recolored on pages 2, 5, 6
ink on pages 2, 5, 6
page images in ~/reMarkable/annotated/Paper section 3 2026-12-28 pages 2026-12-29
```

The ledger records which local file each document was sent from, so a fetch can
tell Claude which source the marks belong to.

## Conventions that make the handwriting readable

The rule file holds the full set. These four do most of the work.

**A wide right margin on drafts I will hand edit.** The draft is rebuilt from
source with room to write. For LaTeX I add one line to a temporary root file
and leave the manuscript alone.

```latex
\geometry{left=0.75in,right=1.9in,top=1in,bottom=1in}
```

**Red ink is an instruction and blue ink is mine.** I mark an edit I want made
in red. I underline and number things for my own reading in blue, and Claude
ignores blue. A mark in any other color is listed back to me with a question.
Before I adopted this, Claude turned my private tracking marks into edits.

**A small fixed vocabulary of marks.** A caret marks an insertion. A circled
capital letter points to a longer note written on an inserted page. An
underlined passage with the word "footnote" beside it moves to a footnote.

**Every edit is listed back before it is applied.** Claude uses my wording as
written, flags any word it could not read, and answers a question I wrote in the
margin separately from the edits. Handwriting gets misread, and the list is
where I catch it.

## What else I use it for

These pieces are tied to my own calendar and notes, so the code is not here.
The same three tools sit underneath all of them.

- **A daily sheet.** Each morning a scheduled Claude run builds a four-page PDF
  and sends it to the tablet. It holds the day's schedule and tasks, a page on
  my active projects, and two short prompts drawn from my reading notes, each
  with ruled space to answer and boxes marked Keep, Change, and Drop. A
  handwritten line I mark with a star becomes a task. An answer I mark Keep
  becomes a note in my files.
- **A reading queue.** A PDF dropped into one folder on my laptop appears on the
  tablet. Moving it to a Done folder on the tablet archives it with my
  highlights.
- **Student papers.** A PDF a student emails me is routed to a folder for that
  course on the tablet.

## Limits

- **rmapi is a community tool.** reMarkable does not support it, and a change to
  the reMarkable cloud can break it without notice.
- **Tested on one setup.** A reMarkable Paper Pro, macOS, and rmapi v0.0.35. The
  code has no macOS-specific calls, but I have not run it elsewhere.
- **Unknown pen colors print black.** rmapi does not know every Paper Pro color.
  A stroke in a color it does not know stays black in the color copy, and the
  fetch reports how many there were.
- **Handwriting recognition is good on edits and weaker on prose.** Short marks
  on a typed page are read reliably, because the printed text around them
  supplies context. A full page of freehand notes is read less reliably.
- **The cloud rate limits.** About twenty calls in a minute. Space bulk sends
  roughly fifteen seconds apart.

## License

MIT. See `LICENSE`.
