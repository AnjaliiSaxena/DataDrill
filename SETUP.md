# DataDrill setup

Folder contents
- `dist/site/index.html` and `dist/site/config.js`: your website. Upload both together.
- `supabase/supabase-setup.sql`: creates the database and its access rules. Run it once. Do not upload it to your website.
- `supabase/supabase-streak.sql`: adds the streak calendar and room day counting. Run it after the setup file. Do not upload it either.

## 1. Create the Supabase project
Sign up at supabase.com and create a new project. Check the current plan limits and pricing there.

## 2. Create the database
In the project, open **SQL Editor**, paste all of `supabase-setup.sql`, and press **Run**.

## 2b. Add the streak calendar and room days
Open a new query, paste all of `supabase-streak.sql`, and press **Run**. If you set up the database earlier, run only this file. It is safe to run again. If you ran an older copy of it, run this new one too.

## 3. Connect the website
Copy the **Project URL** (Connect dialog) and the **publishable key** (Settings > API Keys).
Open `dist/site/config.js` in a text editor such as Notepad and paste them between the quotes.

The publishable key is meant to be public. **Never** use the secret or service_role key.

## 4. Put the website online
Upload the `dist/site` folder to a static host such as Netlify. Note your web address, for example `https://yourname.netlify.app`.
Open the site through this address. Do not double-click the file on your computer: email links and invite links will not work that way.

## 5. Tell Supabase your web address
In **Authentication > URL Configuration**:
- Site URL: `https://yourname.netlify.app/index.html`
- Redirect URLs: add `https://yourname.netlify.app/**`

## 6. Set up email sending (needed before real users sign up)
Supabase's built-in email service only delivers to members of your Supabase team, with a very low hourly limit.
Create an account with an email sending service (for example Brevo or Resend) and enter its SMTP details under **Authentication > SMTP settings**.
The service may require you to verify a sender address or your own domain.
Then check the email limit under **Authentication > Rate Limits**.
Keep **Confirm email** turned on for a public site.
Guide: https://supabase.com/docs/guides/auth/auth-smtp

## 7. Test before sharing
Use two different email addresses on two devices (or one normal and one private window).
- [ ] Sign up, open the confirmation email, log in
- [ ] Choose a name and avatar, then log out and log in again
- [ ] "Forgot password?" sends a link, and the new password works
- [ ] Account 1 creates a room. Account 2 joins with the invite link
- [ ] A third account joins by typing the room ID
- [ ] Each answers a few questions. Others' scores show as Hidden
- [ ] The next day, the earlier date's scores are visible (choose it in "Scores for")
- [ ] Export downloads an Excel file
- [ ] Check all 10 questions in SQL, Python, DAX and Excel: today shows a fire in the calendar, also after logging in on a second device

## How rooms work
- Everyone in a room gets the same dataset. Because members sign up on different dates, each room counts its own days: Room Day 1 is the day the room was created and uses dataset #1.
- A new day starts at midnight India time.
- You see other members' SQL, Python, DAX, Excel and total scores for a day after you finish all 40 questions, or after that day ends.
- Unanswered questions count as 0. Answers submitted after the day ends do not count.
- Room answers are separate from individual practice. Each question gets one attempt per room per day.
- Anyone who has the room ID or invite link and an account can join.

## How days work
- Day 1 is the day the person signed up. Days follow India time. Missed days still count.
- In individual practice, Day N opens dataset #N. Statistics and Machine Learning use that dataset, and both daily lesson sections show topic N. The calendar shows the same day number.
- After Day 100, datasets and lessons start again from the first. The day number keeps counting.
- Users can still choose any other dataset or lesson from the lists.
- In a room, questions and Statistics/Machine Learning follow the room's day. The two lesson sections and the calendar follow the person's own day.
- The 8 sections are in the 3-line menu at the top left.

## How the streak works
- A day earns a fire only when all 4 segments are done: 10 different questions each in SQL, Python, DAX and Excel (40 in total), checked that day, right or wrong. They can come from any dataset, in individual or group mode. Opening a solution alone does not count.
- The streak counts fire days in a row. It stays until a full day is missed.
- The calendar starts empty. Questions done before this update are not counted.
- If saving fails, the site retries today's questions when reopened on the same device the same day.
- Like scores, the streak relies on checks in the browser, so a technical user could fake it.

## Limits to know
- Answers are checked in the browser. A technically skilled user could fake a score, and solutions are visible in the page code.
  Use rooms for friendly practice, not for exams or prizes. Preventing this needs answer checking on a server.
- A person could practise today's dataset individually first, then answer it in a room.
- Individual progress is saved in the browser only, so it does not follow the user to another device. Room scores are saved online.
- There is no screen yet to leave or delete a room, remove a member, or delete an account. You can delete these in the Supabase dashboard.
- Since you collect names and email addresses, add a privacy policy before a public launch.
