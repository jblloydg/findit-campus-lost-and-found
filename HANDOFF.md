# Find-IT Handoff — Task 3: Search, Filters, and Possible LOST/FOUND Matches

## 1. Feature completed

**Task 3 only.** Nothing else in the app was changed.

**Enhanced search and filters** on the **Browse items** page (`/home/`):
- The keyword search, the **Lost / Found** filter, and the **Status** filter work exactly as before.
- New **Category** filter with seven choices: Bags, Electronics, Clothing, IDs/Cards, Accessories, School Supplies, and Other.
- New **Item date From / To** filter:
  - Enter only **From** to see items on or after that date.
  - Enter only **To** to see items on or before that date.
  - Enter both for a range. For a single day, use the same date in both boxes.
  - If **From** is later than **To**, the two dates are swapped automatically.
- "Item date" means the poster's approximate date. If a post has no approximate date, the day it was posted is used.
- All filters can be used together. The page adds them up, so every filter you set must match.
- A **Clear filters** link appears whenever any filter is on.
- The new filters sit in a second row inside the existing search panel. Nothing else was redesigned.
- Each post card and post page now shows the item's category as a small grey label.

**Item category on posts:**
- The Create post and Edit post forms have a new **Item category** dropdown. It defaults to **Other**.
- Administrators can also filter posts by category in Django admin.

**Possible Matches for LOST posts:**
- When a user publishes a **LOST** post, Find-IT checks it against existing **FOUND** posts.
- If any are similar, the user sees a message saying how many it found.
- The LOST post's page shows a **Possible Matches** section with up to 5 FOUND posts, ranked from highest to lowest score.
- Each match shows:
  - a score in percent and a label: **Strong match** (70% or more), **Good match** (50–69%), or **Possible match** (30–49%)
  - the post's category and status
  - the reasons it matched, such as "Similar title · Same category · Close dates"
- The list is worked out each time the page opens, so FOUND posts added later also appear.
- **Only the LOST post's author, staff, and administrators** see the section. Other visitors do not.
- The section is hidden once the LOST post is archived, closed, returned, or claimed.

**How the score works** (rule-based, in `core/matching.py`, with no AI service):

| Rule | Up to | How it is measured |
| --- | --- | --- |
| Title | 40 points | How many important words the two titles share |
| Description | 25 points | How many important words the two descriptions share |
| Category | 20 points | 20 if both posts have the same category. 8 if both are "Other". 0 if the categories differ. |
| Date | 15 points | 15 if found within 3 days of when it was lost, 10.5 within a week, about 7 within two weeks, about 4 within a month |

Before scoring, the words are cleaned up:
- Filler words are removed, such as "the", "lost", "found", "item", and common Filipino words like "ang" and "yung".
- Plurals are reduced to the singular, such as keys → key.
- Common synonyms are treated as the same word, such as backpack = bag, tumbler/aquaflask = bottle, cellphone = phone, and payong = umbrella.

These rules keep unrelated posts out of the list:
- The two posts must share at least one real item word. Colors, sizes, and materials do not count on their own. For example, a black wallet is not matched to a black umbrella.
- A FOUND item dated more than 3 days **before** the LOST item's date is skipped.
- Scores below 30 are not shown.
- Only FOUND posts that are **Open for Claim**, **Claim in Progress**, or **At Guard House** are checked. They must also be active (not archived) and posted by someone else.

**Location:** the feature does not collect, store, or filter by location.

## 2. Starting version

| | Commit |
| --- | --- |
| **Starter commit (your upload)** | `615e9cfe835c647208bb8a3088a52955763f9ee6` — "Add Find-IT source archive" |
| Source unpacked from the zip, with no code changes | `ba12ca12b36c062bdc52e2d5265cc0a8a1d63b86` — "Unpack Find-IT source into repository root" |
| Task 3 | the commit that adds this HANDOFF.md, on top of `ba12ca1` |

The Git history was kept as it was. The original `Find-IT-local-app.zip` is no longer in the current files, but you can still get it from commit `615e9cf`.

## 3. Files changed

**New files:**
- `core/matching.py`: the scoring rules and the database query for possible matches.
- `core/migrations/__init__.py`
- `core/migrations/0001_initial.py`: the starter database schema, unchanged. The starter had no migration files.
- `core/migrations/0002_itempost_category.py`: adds the category field.
- `templates/core/_possible_matches.html`: the Possible Matches section.
- `HANDOFF.md`: this file.

**Changed files:**
- `core/models.py`: adds the `ItemPost.Category` choices and the `ItemPost.category` field.
- `core/forms.py`: adds `category` to the post form.
- `core/views.py`:
  - `home` gets the category and date filters.
  - `post_detail` gets the possible matches.
  - `create_post` shows the "possible matches" message after a LOST post is published.
- `core/admin.py`: category added to the post list and its filters.
- `templates/core/home.html`: category dropdown, date row, Clear filters link, and category label on cards.
- `templates/core/post_form.html`: Item category dropdown.
- `templates/core/post_detail.html`: category label and the Possible Matches section.
- `static/css/app.css`: styles for the date row and the match list. They are added below the existing rules, and no existing styles were removed.

Claims, messaging, chat, roles, staff and admin pages, notifications, and timers were not changed.

## 4. Database fields and migrations

**One new field** on `core.ItemPost`:
- `category` — a short text field (`CharField(max_length=20)`).
- Allowed values: `BAGS`, `ELECTRONICS`, `CLOTHING`, `IDS_CARDS`, `ACCESSORIES`, `SCHOOL_SUPPLIES`, `OTHER`.
- Default: `OTHER`. It is indexed so filtering stays fast.
- Posts that already exist receive `OTHER`.

**Migrations:**
- `core/migrations/0001_initial.py`
  - The starter project had no migration files. Its README told you to run `makemigrations` yourself.
  - This file records the starter schema with no changes, so everyone uses the same migration history.
- `core/migrations/0002_itempost_category.py` adds the `category` field.

No other tables or fields were added or changed. The matching scores are worked out when the page opens and are not saved in the database.

The local `db.sqlite3`, `.env`, uploaded photos, and virtual environment are not in the repo. They are already listed in `.gitignore`.

## 5. Set up and run on Windows PowerShell

Install Python 3.12 or later and Git. Then:

```powershell
# 1. Get the code (skip if you already have a fresh clone)
git clone https://github.com/jblloydg/findit-campus-lost-and-found.git
cd findit-campus-lost-and-found

# 2. Create and activate a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install packages
python -m pip install --upgrade pip
pip install -r requirements.txt

# 4. Create the database from the included migrations and add demo accounts
python manage.py migrate
python manage.py seed_demo

# 5. (Optional check) should print "No changes detected"
python manage.py makemigrations --check --dry-run

# 6. Start the site and its timer runner
.\start_findit.ps1
```

Open http://127.0.0.1:8000/.

If PowerShell blocks the activation step or the starter script, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then repeat the step that was blocked.

**If you already ran the old starter on this computer:** that copy made its own `core\migrations` files and a `db.sqlite3` that won't match the migrations in this version. Follow these steps in the project folder, while the server is stopped:

```powershell
Remove-Item db.sqlite3 -ErrorAction SilentlyContinue
Remove-Item -Recurse core\migrations -ErrorAction SilentlyContinue
git pull
python manage.py migrate
python manage.py seed_demo
```

This deletes only your local demo data.

## 6. How to see the feature working

The demo accounts come from `seed_demo`. They are fictional and for local use only:

| Account | Password |
| --- | --- |
| `2026-0001` (Alex, finder) | `DemoFindIt!2026` |
| `2026-0002` (Jamie, claimant) | `DemoFindIt!2026` |
| `security.demo` (Staff) | `DemoStaff!2026` |

The seed already contains:
- a **FOUND** post, "Blue insulated bottle", by Alex
- a **LOST** post, "Black folding umbrella", by Jamie

Both start in the **Other** category.

### A. Add a few FOUND posts (as Alex)
1. Sign in as `2026-0001` and click **＋ Create post**.
2. Create a **Found** post:
   - Title: **Black backpack**
   - Category: **Bags**
   - Approximate date: today
   - Description: "Black backpack with a few notebooks"
   - Five private questions: any five different questions
3. Create another **Found** post:
   - Title: **Phone charger**
   - Category: **Electronics**
   - Approximate date: about 10 days ago
   - Description: "White charger with a USB cable"
   - Five private questions: any five different questions

### B. Test the search and filters
1. Go to **Browse items** (`/home/`).
2. Set **Category = Bags** and click **Search**. Only "Black backpack" should appear.
3. Set **Category = Electronics** together with **Found**. Only "Phone charger" should appear.
4. Clear the filters. Set **From** and **To** to today's date and search. The charger, which is dated 10 days ago, should disappear. The posts dated today should remain.
5. Set only **To** to 5 days ago. Only the charger should remain.
6. Try a combination: keyword **bottle**, type **Found**, category **Other**. Only "Blue insulated bottle" should appear.
7. Click **Clear filters**. All listings should come back.
8. Check that the keyword box, **Lost/Found**, and **Status** still work the same as before.

### C. Test Possible Matches (as Jamie)
1. Sign out, then sign in as `2026-0002`.
2. Create a **Lost** post:
   - Title: **Blue water bottle**
   - Category: **Other**
   - Approximate date: today
   - Description: "Blue tumbler with a silver lid"
3. Click **Publish post**. You should see the message "We found 1 possible match among found items".
4. On the post page, find the **Possible Matches** section. "Blue insulated bottle" should appear with a **Strong match** score, about 75%.
5. Create another **Lost** post:
   - Title: **Black backpack with notebooks**
   - Category: **Bags**
   - Approximate date: today
   - Description: "Black backpack, has my notebooks inside"
6. Alex's "Black backpack" should appear as a **Strong match**, about 92%. The bottle and charger should **not** appear.
7. Create a **Lost** post:
   - Title: **Black wallet**
   - Category: **Accessories**
   - Approximate date: today
   - Description: "Small black leather wallet"
8. You should get **no matches**. Sharing the color "black" with the backpack is not enough.
9. **Privacy check:** open one of Jamie's LOST posts as Alex. No Possible Matches section should show. Open it as `security.demo` (staff) and the section should show.
10. **Ranking check:** as Alex, add another Found post:
    - Title: **Bottle**
    - Category: **Other**
    - Approximate date: today
    - Description: "Blue bottle"

    Then sign in as Jamie and open the "Blue water bottle" post again. Both bottles should be listed, highest score first: "Blue insulated bottle" (about 75%, Strong match), then "Bottle" (about 68%, Good match).

## 7. Unfinished items and setup notes

- **This version has not been run with Django yet.** I couldn't install packages in my environment, so I couldn't run `migrate` or open the site. What I did check:
  - All Python files compile.
  - Every template block is balanced.
  - The scoring rules give the expected results on sample posts. For example, the blue bottle scores 75 (Strong), and a black wallet, an umbrella, and a backpack get no match against a bottle.
  - Please run steps 5 and 6 above. If `migrate` or `makemigrations --check` reports a problem, send me the exact error text.
- **The migration files were written by hand** from the models, because Django wasn't available to generate them. If `makemigrations --check` ever says changes were detected, run `python manage.py makemigrations core` and commit the new file. Nothing in the database will be lost.
- **Existing posts are set to "Other".** Authors can edit their posts to choose a better category.
- **No notifications for new matches.** If a matching FOUND post is added after the LOST post, the owner sees it the next time they open their LOST post. Find-IT does not notify them.
- **Matching works one way.** FOUND posts do not show matching LOST posts. Task 3 asked only for LOST → FOUND.
- **Matching uses simple word rules.** A different word that isn't in the synonym list won't count as the same item. For example, "rucksack" is not on the list yet, so it won't match "bag". You can add words to `SYNONYMS` in `core/matching.py`.
- The README's step `python manage.py makemigrations core` is still safe to run. It should now report "No changes detected".
- No real student data, passwords, or secret keys were added. The only credentials in the repo are the existing public demo passwords used by `seed_demo`.
