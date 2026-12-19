# WarmRelay
Connecting blankets & winter gear between donors, volunteers, and shelters — with deadlines, automatic reopening, and delivery codes.

## Links
* **Live App:** https://warmrelay.amplify.app
* **Demo Video:** *(paste your YouTube Unlisted or Google Drive link here)*

## How It Works
1. **Post (Red — Open):** A shelter posts an urgent need (or a donor offers items) with no login and receives a private **4-digit verification code**.
2. **Claim (Blue — Claimed):** A volunteer claims the pickup so nobody duplicates the trip. If the timer expires, it automatically reopens.
3. **Verify (Green — Delivered):** On handoff, entering the matching 4-digit code confirms delivery and updates the live counter.
4. **Share:** Every card includes a one-click **Share on WhatsApp** button with a pre-filled message and live pickup link.

## Setup (region `ap-south-1`)
Start with an empty `Needs` table.
1. **DynamoDB:** table `Needs`, partition key `id` (String).
2. **Lambda (Python 3.12):** paste `lambda_function.py`, Deploy, timeout 30 seconds.
3. **Lambda role (IAM):** allow `dynamodb:PutItem`, `Scan`, `UpdateItem` on the table.
4. **Function URL:** auth `NONE`, CORS origin `*`, header `content-type`, methods `GET` and `POST`.
5. Put the URL into `index.html`, zip it, upload to **Amplify** (Deploy without Git).

## Optional, after the basics work
* **Demo timer:** Lambda environment variable `CLAIM_MINUTES = 2` (default `60`).
* **Email alerts:** create an SNS topic, subscribe your email and confirm it, set `TOPIC_ARN`, and allow `sns:Publish` on the topic.
* **Automatic checks:** EventBridge Scheduler, every 5 minutes, target this Lambda. Without it, claims reopen when someone loads the page.

## Donations
Anyone can choose **"I want to donate items"**. A volunteer claims the pickup and confirms it with the poster's code. Donors should meet volunteers in public places and never post a home address.

## Limits
Prototype with no login. Anyone can post or claim. Use made-up data only.

## AI Tools Used & My Contributions
* **Claude:** generated the first version of `index.html` and `lambda_function.py`.
* **Gemini:** helped structure the demo video script, README, and intro/closing slides.
* **My work:** set up and configured AWS (DynamoDB, Lambda, IAM, Function URL, Amplify), tested the full end-to-end flow and backend updates, verified edge cases (red → blue → code → green), and recorded the live demo video.
