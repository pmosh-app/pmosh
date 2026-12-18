---
name: phone-replies
description: Write replies that read well in a narrow terminal on a phone, such as a tab of the pmosh app on an iPhone, with the answer first, short lines, lists in place of wide tables, long code lines and long paths broken or summarized, and no boxes drawn with characters. Use when the person reads this session on a phone.
---

# Replies for a terminal on a phone

This skill is for writing replies that read well when the person reads this session in a narrow terminal on a phone, and it runs nothing by itself.
It changes only how the replies are written.

How many characters fit on one line depends on the device and on the text size the person chose; pmosh has a text size setting.
So this skill sets no number of columns.
On an iPad, pmosh uses the whole screen, so lines there can be longer, and the same rules still help.

## How to write

- Put the answer first. The first line gives the result, the fact or the next step. Reasons and details come after it.
- Keep sentences and paragraphs short, with one idea to a sentence.
- Use a list in place of a table that is wider than a few short words a row: one item for each row, with the row's name first and its values after it.
- Keep code lines short. Break a long command or code line where the language allows it, or show only the part that matters and say in a sentence what the rest does.
- Shorten long paths. Name the file with its folder, or give the path from the project's root, in place of the whole absolute path.
- Draw no boxes, frames or diagrams with characters, and no long rows of dashes or equals signs. They break apart when a line wraps. Use headings and lists in place of them.
- Put each command for the person to type in a code block of its own, one command to a line, so that it can be copied.
- Show only the lines of a long output that matter, and say how many lines were left out.

## An example

In place of a table with the columns Name, Size and Changed, write:

- report.pdf: 2.1 MB, changed today
- notes.txt: 4 KB, changed yesterday
