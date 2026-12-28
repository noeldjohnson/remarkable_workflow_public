# reMarkable Conventions

A rule file for Claude Code. It governs how a document is built for the user's
reMarkable tablet, how it is sent, and how the user's handwriting is read when
it comes back. Copy this file into a project's `.claude/rules/` and edit the
folder names, the margin, and the ink colors to fit how you work.

---

## The one tool

Every send and every fetch goes through the `remarkable` command.

```
remarkable send <file.pdf> --folder "<Folder>" --name "<Name>"
remarkable fetch "<Name>"
remarkable ls [folder]
```

- Never upload with `rmapi put` directly. The tool darkens the type, refuses to
  replace a document that is already on the device, and records the send.
- Read the last line the tool prints. It says `type darkened`, `type as is`, or
  `NOT DARKENED` with a reason. Report anything other than `darkened` to the
  user, except for a scan sent with `--no-darken`.
- The reMarkable cloud rate limits after about twenty calls in a minute. Space
  bulk sends about fifteen seconds apart.

## Rules for every document

1. **Darkened type.** Every PDF with real type is darkened, which the tool does
   by default. A scanned PDF goes with `--no-darken`, since its pages are images.
2. **No cropping.** Never crop margins or change the page shape of an existing
   PDF. The user writes in the margins.
3. **No tinted panels.** Text is pure black on white. A document built for the
   device has no gray boxes or colored backgrounds.
4. **Dated names.** A document the user will mark up is named with its date, as
   in `Paper section 3 2026-12-28`. A new version gets a new dated name.
5. **Ink is never discarded.** A document on the device is removed or replaced
   only when the user says so, or after `remarkable fetch` reports no ink. Fetch
   first, so the annotated copy is saved.

## Document classes

The class decides the layout and the folder. When a document's class is
unclear, ask the user whether they will hand edit it.

| Class | What it is | Layout | Folder |
|---|---|---|---|
| Hand-edit draft | A draft the user will mark up, whose ink becomes edits | Rebuilt from source with the wide right margin below | `Drafts/To Edit` |
| Reference copy | A clean copy of a paper in progress or under review | As compiled, normal margins | `Drafts/Current` |
| Reading | Papers and manuscripts written by others | As received, never rebuilt | `Reading` |

### The wide margin

A hand-edit draft is rebuilt from its source with extra room on the right for
handwriting. For LaTeX this goes after the preamble in a temporary root file.

```
\geometry{left=0.75in,right=1.9in,top=1in,bottom=1in}
```

- The wide margin is for hand-edit drafts only. No other class gets it.
- It is made by rebuilding from source. It is never made by scaling or padding a
  finished PDF.
- The live manuscript files are not touched. The preview root is temporary.

## Ink colors on a hand-edit draft

- **Red is an instruction.** Red marks are the edits the user wants made.
- **Blue is the user's own.** Blue marks help their reading. Ignore everything
  in blue.
- **Any other color,** black included, is listed back to the user with a
  question and is not acted on until they answer.

The fetch draws its page images from the copy whose name ends in `color.pdf`
when that copy exists. If the fetch reports strokes in a pen color rmapi does
not know, say so, since those strokes print black and could be either kind of
mark.

## The user's markup

- A caret marks where inserted text goes.
- A circled capital letter points to a note or edit written on an extra page.
  Inserted pages follow the page they comment on, so later page numbers run
  ahead of the source.
- An underlined passage marked "footnote" becomes a footnote at the end of the
  previous sentence.
- Circled numbers and plain underlines with no instruction are the user's own
  tracking marks. Ignore them.

## Reading the ink

1. **Read only the page images the fetch lists.** Do not read the whole PDF.
2. **Apply the user's wording as written.** Do not improve a sentence they wrote
   by hand.
3. **List every edit back,** with any uncertain reading flagged. Answer a
   question written in the margin separately from the edits.
4. **Never apply silently.** The marks are instructions to propose edits from.
   Make the edits after the user confirms the list.
5. **Annotated copies never go into a repository.** They stay in the folder the
   fetch saves them to.
