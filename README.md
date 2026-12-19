# WarmRelay
Winter donation pickups with deadlines, automatic reopening and delivery codes.

## Setup (region ap-south-1). Start with an empty `Needs` table.
1. DynamoDB: table `Needs`, partition key `id` (String).
2. Lambda (Python): paste `lambda_function.py`, Deploy, timeout 30 seconds.
3. Lambda role: allow `dynamodb:PutItem`, `Scan`, `UpdateItem` on the table.
4. Function URL: auth NONE, CORS origin `*`, header `content-type`, methods GET and POST.
5. Put the URL into `index.html`, zip it, upload to Amplify (Deploy without Git).

## Optional, after the basics work
- Demo timer: Lambda environment variable `CLAIM_MINUTES` = `2` (default 60).
- Email alerts: create an SNS topic, subscribe your email and confirm it, set
  `TOPIC_ARN`, and allow `sns:Publish` on the topic.
- Automatic checks: EventBridge Scheduler, every 5 minutes, target this Lambda.
  Without it, claims reopen when someone loads the page.

## Donations
Anyone can choose "I want to donate items". A volunteer claims the pickup and confirms it with the poster's code.
Donors should meet volunteers in public places and never post a home address.

## Limits
Prototype with no login. Anyone can post or claim. Use made-up data only.

## AI tools used
Claude wrote the first version of the code. (Add others and your own changes.)
