---
name: remarkable
description: Send a draft or a reading to the user's reMarkable tablet, or fetch a document back and turn the user's handwriting into proposed edits. Use when the user asks to put something on the reMarkable, says they have marked up a document by hand, or asks you to read their handwritten edits.
---

# The reMarkable loop

The user edits drafts by hand on a reMarkable tablet. You send the documents and
you read the ink that comes back. The conventions are in
`.claude/rules/remarkable-conventions.md`. Read that file before the first send
or fetch of a session.

All device work goes through the `remarkable` command. Never call `rmapi`
directly to upload.

## Sending

1. **Decide the class.** A draft the user will hand edit is a hand-edit draft.
   Anything they will only read is a reference copy or a reading. If you cannot
   tell, ask whether they will mark it up.
2. **Build a hand-edit draft with the wide right margin.** Rebuild from source
   in a temporary root file. Do not edit the live manuscript and do not pad a
   finished PDF. Other classes go as they are.
3. **Send it with a dated name.**

   ```
   remarkable send <file.pdf> --folder "Drafts/To Edit" --name "<Paper> <section> <YYYY-MM-DD>"
   ```

   Pass `--no-darken` only for a scanned PDF.
4. **Report the result.** Give the folder and name on the device and the last
   line the tool printed. If it says `NOT DARKENED`, say why.

If the tool refuses because the name is already on the device, do not remove the
old copy. Send under a new dated name, or ask the user.

## Fetching and reading

1. **Fetch.**

   ```
   remarkable fetch "<name on device>"
   ```

   The output names the source file, the pages that carry ink, and one PNG for
   each of those pages.
2. **Read only those page images.** Do not read the full PDF. If the output says
   note pages were inserted, page numbers after an insert run ahead of the
   source by one for each insert.
3. **Sort the marks by color.** Red is an instruction. Blue is the user's own
   reading mark and is ignored. Any other color is listed back with a question.
4. **Open the source the ledger names** and find where each red mark applies.
5. **List every edit back before changing anything.** For each one give the
   page, the text it applies to, and your reading of the handwriting. Flag any
   word you are unsure of. Use the user's wording as written. Answer a question
   they wrote in the margin separately.
6. **Apply the edits after the user confirms.** Then say which were applied and
   which are still open.

## Cleaning up

Remove a document from the device only when the user says so, or after a fetch
reports no ink. Fetch first, so the annotated copy is saved. Annotated copies
are never committed to a repository.
