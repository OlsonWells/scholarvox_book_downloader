# Scholarvox Scrapper

This project is a simple automation tool designed to help you access a book that is only available for online reading on ScholarVox, when no official download option is provided.

The goal is not to bypass access controls, but to automate page-by-page reading for personal use, for example to enable offline consultation or note-taking.

## How it works

1. Open the book on ScholarVox and copy its URL.
2. Determine the total number of pages in the book (usually visible in the reader interface).
3. Configure the script with:
   - the book URL
   - the total number of pages
4. Run the script. Pages are processed sequentially.

If the script stops or crashes in the middle of execution, you do not need to restart from the beginning. You can resume from where it stopped using the resume_page variable.
