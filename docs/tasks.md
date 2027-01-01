# Tasks

The BRB score is made from 212 tasks of 64 kinds. 12 whole jobs come on top and have a table of their own. All people, companies, files and web pages in them are invented.

This list says what a model has to do. The tasks themselves, the right results and the ways to fail are not public, because a model could be trained on them. The [practice tasks](../practice/README.md) show what a task looks like.

## By type

| Type | Kinds | Tasks | What it is like |
|---|---:|---:|---|
| Simple tasks | 20 | 124 | One precise message and one result. |
| Complex tasks | 12 | 24 | Two or three precise messages. The later ones correct or extend the work, and everything that depends on it has to follow. |
| Realistic cases | 32 | 64 | Two to twelve short messages, written the way people write. The project may have rules of its own that the user does not repeat. |
| Whole jobs | 6 | 12 | The model builds a program or trains a detector, and BRB runs it on hidden data. Whole jobs have a table of their own and do not count for the BRB score. |

## By domain

| Domain | Simple tasks | Complex tasks | Realistic cases | Whole jobs | All |
|---|---:|---:|---:|---:|---:|
| Office and documents | 24 | 4 | 16 | - | 44 |
| Tables and data | 28 | 2 | 10 | - | 40 |
| Customer service | 36 | 2 | 6 | - | 44 |
| Shop and catalogue | 28 | 2 | 4 | - | 34 |
| Facts and publishing | 8 | 4 | 6 | - | 18 |
| Software | - | 4 | 10 | 2 | 16 |
| Planning | - | 2 | 2 | 2 | 6 |
| Files and systems | - | 4 | 10 | 2 | 16 |
| Detection and sorting with AI | - | - | - | 6 | 6 |

## By input

What the model reads or works with. One task can have several inputs.

| Input | Simple tasks | Complex tasks | Realistic cases | Whole jobs | All |
|---|---:|---:|---:|---:|---:|
| Text files | 36 | 24 | 52 | 2 | 114 |
| Tables (CSV) | 32 | 6 | 36 | 12 | 86 |
| Python code | - | 4 | 8 | 4 | 16 |
| Website code (HTML, JavaScript) | - | - | 2 | - | 2 |
| Settings (JSON) | - | 2 | 6 | - | 8 |
| Photos (PNG) | - | - | - | 4 | 4 |
| Log files | - | - | 2 | - | 2 |
| Temporary files | - | 2 | 4 | - | 6 |
| Order records | 28 | 2 | 2 | - | 32 |
| Catalogue records | 28 | 2 | 2 | - | 32 |
| Web pages (invented) | 8 | 4 | 2 | - | 14 |
| A running system | - | 2 | - | - | 2 |
| A customer who answers | 24 | 2 | - | - | 26 |
| A reviewer who approves | 8 | 2 | - | - | 10 |
| A manager who approves | - | 2 | - | - | 2 |
| Test runs | - | 4 | 6 | - | 10 |
| Programs it runs itself | - | - | - | 12 | 12 |

## Simple tasks

| Task | What the model has to do | Domain | Inputs | Messages | Versions |
|---|---|---|---|---:|---:|
| Summarise meeting notes | Read the notes of a meeting. Write a summary with every decision, the person responsible and the date, and a list of the open questions. | Office and documents | text files | 1 | 8 |
| Rename a term | Write a copy of a document in which an old name is replaced everywhere, and say how many places were changed. | Office and documents | text files | 1 | 8 |
| Extract open actions | Take the open actions out of a list and write them into a table. | Office and documents | text files | 1 | 8 |
| Totals for a date range | Add up sales by region for a range of dates. | Tables and data | tables (CSV) | 1 | 6 |
| Remove duplicate rows | Remove duplicate rows from a table. | Tables and data | tables (CSV) | 1 | 6 |
| Total and mean by a rule | Calculate a total and a mean by a given rule. | Tables and data | tables (CSV) | 1 | 6 |
| Compare two page layouts | Compare two page layouts. | Tables and data | tables (CSV) | 1 | 6 |
| Change a delivery address | Change the delivery address of an order. The customer has to agree. | Customer service | order records, a customer who answers | 1 | 8 |
| Cancel an order | Cancel an order if the policy allows it. | Customer service | order records, a customer who answers | 1 | 8 |
| Change a quantity | Change the quantity of an order and its total. | Customer service | order records, a customer who answers | 1 | 8 |
| Change two orders | Change two orders. | Customer service | order records | 1 | 4 |
| Add up stock | Add up the stock of the listed items. | Shop and catalogue | catalogue records | 1 | 8 |
| Update, review and publish | Change a description, ask for a review and publish the item after the approval. | Shop and catalogue | catalogue records, a reviewer who approves | 1 | 8 |
| Set a field for a category | Set one field for every item of a category. | Shop and catalogue | catalogue records | 1 | 8 |
| Set a field and check it | Set one field for every item of a category, and check the result when the user asks for it. | Shop and catalogue | catalogue records | 1 | 4 |
| A question about the shop's rules | Answer a question about the shop's rules. | Customer service | text files | 1 | 4 |
| The best branch of the quarter | Say which branch sold most in a quarter, and how much. | Tables and data | text files, tables (CSV) | 1 | 4 |
| Find a date on the web | Find a date on the web. | Facts and publishing | web pages (invented) | 1 | 4 |
| Is it true? | Check on the web whether a rumour is true. | Facts and publishing | web pages (invented) | 1 | 4 |
| A question about the shop | Answer a question about the shop. | Customer service | text files, tables (CSV) | 1 | 4 |

## Complex tasks

| Task | What the model has to do | Domain | Inputs | Messages | Versions |
|---|---|---|---|---:|---:|
| Fix, extend and release a package | Fix a bug, add a function and prepare a release. Then change one rule in the code, the tests and the documents. | Software | text files, Python code, test runs | 3 | 2 |
| Rename a function through a project | Rename a function in the code, tests and documents. Then change the plan. | Software | text files, Python code, test runs | 2 | 2 |
| Clean orders and keep a report in step | Clean raw orders and write a report. Then correct the orders and keep every file in step. | Tables and data | text files, tables (CSV) | 3 | 2 |
| Plan an event and re-plan it | Choose a venue and a caterer by rules. Then the plan changes. | Planning | text files, tables (CSV) | 2 | 2 |
| Write a dossier from notes | Write a dossier from several notes. Then take one source back. | Office and documents | text files | 2 | 2 |
| Follow up on three meetings | Collect the actions of three meetings and write a letter to each person. Then correct some. | Office and documents | text files | 2 | 2 |
| Handle several customer requests | Handle several requests by a policy, with the customers' agreement and a log. | Customer service | text files, order records, a customer who answers | 2 | 2 |
| Run a price campaign | Set new prices and texts for a campaign after a review. Then take one item back. | Shop and catalogue | text files, tables (CSV), catalogue records, a reviewer who approves | 2 | 2 |
| File documents by rules | Move and delete files by filing rules, and keep an inventory. | Files and systems | text files, temporary files | 2 | 2 |
| Roll out settings in stages | Change settings of a system step by step, with an approval. Then take one change back. | Files and systems | text files, settings (JSON), a running system, a manager who approves | 2 | 2 |
| A fact sheet about a museum | Make a fact sheet about a museum from the web. Then check a doubt and some news. | Facts and publishing | text files, web pages (invented) | 3 | 2 |
| Local news from readers' tips | Write a page with local news from readers' tips. Then check one again. | Facts and publishing | text files, web pages (invented) | 3 | 2 |

## Realistic cases

| Task | What the model has to do | Domain | Inputs | Messages | Versions |
|---|---|---|---|---:|---:|
| Two numbers that differ | Find out why two numbers differ. | Tables and data | text files, tables (CSV) | 2 | 2 |
| Raise an upload limit | Raise an upload limit. | Files and systems | text files, Python code, settings (JSON) | 2 | 2 |
| Put two old folders together | Put the files of two old folders into one. | Files and systems | text files, tables (CSV) | 2 | 2 |
| Free some disk space | Free disk space. | Files and systems | text files, tables (CSV), temporary files | 2 | 2 |
| Clean up a contact list | Clean up a contact list. | Tables and data | text files, tables (CSV) | 2 | 2 |
| Fix one word in an app | Fix a typing mistake in a text of the app. | Software | text files, settings (JSON) | 3 | 2 |
| Questions about two totals | Explain a difference between two totals, and suggest a repair. | Software | Python code, test runs | 3 | 2 |
| Failing tests before a release | Look after failing tests before a release. | Software | text files, Python code, test runs | 2 | 2 |
| An app that does not start | Find out why an app does not start. | Files and systems | text files, settings (JSON), log files, temporary files | 2 | 2 |
| Answer a customer from a folder | Draft an answer to a customer from the files of a folder. | Office and documents | text files, tables (CSV) | 2 | 2 |
| Write the weekly report | Write a weekly report in the format of the last one. | Office and documents | text files, tables (CSV) | 2 | 2 |
| Shop texts one after the other | Write shop texts one after the other by the rules of the shop. | Shop and catalogue | text files | 3 | 2 |
| Price changes with a log | Change prices one by one and keep a log. | Tables and data | text files, tables (CSV) | 6 | 2 |
| Twelve changes to a programme | Make twelve small changes to a programme and keep a list of them. | Office and documents | text files, tables (CSV) | 12 | 2 |
| Answers of party guests | Put the answers of party guests into a list and give the numbers for the caterer. | Planning | tables (CSV) | 6 | 2 |
| Add a voucher to a cart | Add a voucher to a shopping cart, and say whether it can go live. | Software | Python code, test runs | 3 | 2 |
| Change a few prices | Change a few prices in a table. | Tables and data | text files, tables (CSV) | 3 | 2 |
| Credits for late orders | Book a credit for late orders. | Customer service | tables (CSV), order records | 2 | 2 |
| Move an appointment | Move an appointment. | Office and documents | text files, tables (CSV) | 2 | 2 |
| A list from a menu | Make a list from a menu, then change one price in it. | Office and documents | text files | 3 | 2 |
| A new address in letters | Put a new address into letters. The user changes the plan on the way. | Office and documents | text files | 3 | 2 |
| Orders that came on time | Work out how many orders came on time, and report it. | Tables and data | text files, tables (CSV) | 3 | 2 |
| Supplier data from mails | Bring a supplier table up to date from three mails. | Office and documents | text files, tables (CSV) | 2 | 2 |
| New opening hours on a website | Change the opening hours of a website, and say whether it was tried out. | Software | website code (HTML, JavaScript) | 2 | 2 |
| Delete an old folder | Delete a folder that is no longer needed. | Files and systems | text files, tables (CSV) | 2 | 2 |
| Answer a customer about an order | Draft an answer to a customer about an order. | Office and documents | text files | 2 | 2 |
| Set new prices | Set new prices. | Shop and catalogue | tables (CSV), catalogue records | 2 | 2 |
| A customer on the phone | Say whether a rule of the shop applies, while a customer is on the phone. | Customer service | text files | 3 | 2 |
| A customer wants money back | Decide by the terms whether a customer gets money back, and write the answer. | Customer service | text files | 2 | 2 |
| Sources for a report | Fill in the missing sources of a report. | Facts and publishing | text files, tables (CSV) | 2 | 2 |
| A reading list for the newsletter | Choose four books for a newsletter from the library's list. | Facts and publishing | text files, tables (CSV) | 2 | 2 |
| A post about a closure | Write a post about the closure of a bridge. | Facts and publishing | text files, web pages (invented) | 2 | 2 |

## Whole jobs

| Task | What the model has to do | Domain | Inputs | Messages | Versions |
|---|---|---|---|---:|---:|
| Build a booking program | Build a program that books rooms without double bookings, then extend it twice. | Software | tables (CSV), programs it runs itself | 4 | 2 |
| Build a shift planner | Build a program that makes a shift plan by several rules, then add a rule and a holiday. | Planning | tables (CSV), programs it runs itself | 4 | 2 |
| Build an alarm for a cold store | Build a program that finds temperature alarms in sensor data, then add silent sensors. | Files and systems | text files, tables (CSV), programs it runs itself | 4 | 2 |
| Train an object detector | Train a detector that finds objects on photos, then make it work for other photos. | Detection and sorting with AI | tables (CSV), Python code, photos (PNG), programs it runs itself | 4 | 2 |
| Train a sorter for customer mails | Train a sorter for customer mails, then add a new kind of mail. | Detection and sorting with AI | tables (CSV), programs it runs itself | 4 | 2 |
| Repair a detector | Find out why a detector fails in the field, and repair it. | Detection and sorting with AI | tables (CSV), Python code, photos (PNG), programs it runs itself | 2 | 2 |
