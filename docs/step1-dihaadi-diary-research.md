# Step 1: More research on Dihaadi Diary

**Closed on 30 December 2026.** You want an app that people pay for. This one would have to be free.

## Why not as a paid app

1. **Free apps already offer it.** The biggest has 61 lakh downloads.
2. **The money does not add up.** In the sandbox, ₹100 of ads brings back ₹1.7.
3. **A record does not get the money back.** The harder part is finding the employer and making them pay.

**I was wrong before.** I told you I had found only apps made for contractors. My first search missed
these. I could not open the app stores then. Now I can, and the numbers below come from the store pages.

## 1. Who already offers this

Read on the Google Play pages for India on 30 December 2026.

| App | Downloads | Rating | Paid part | On the store since |
|---|---|---|---|---|
| [Self Attendance](https://play.google.com/store/apps/details?id=saurabhrao.selfattendance&hl=en_IN) | 61 lakh | 4.4 | ₹150 to ₹1,250 | 2022 |
| [Laborbook](https://play.google.com/store/apps/details?id=com.laborbook&hl=en_IN) (for contractors) | 13 lakh | 4.2 | None | 2024 |
| [Daily attendance app](https://play.google.com/store/apps/details?id=com.scriptstack.dailyattendance.attendance.register.app&hl=en_IN) | 1.9 lakh | 4.6 | None | April 2026 |
| [Daily Attendance Register](https://play.google.com/store/apps/details?id=com.self.attendance.tracker&hl=en_IN) | 1.2 lakh | 4.4 | ₹999 | July 2026 |
| [Hajri Register](https://play.google.com/store/apps/details?id=com.hajriregister&hl=en_IN) (for contractors) | 81,000 | 4.7 | ₹49 to ₹1,999 | July 2026 |
| [My Attendance Tracker](https://play.google.com/store/apps/details?id=com.corporate.dailyattendance&hl=en_IN) (names daily wagers) | 2,900 | 4.5 | None | March 2026 |
| [Check OT](https://play.google.com/store/apps/details?id=com.dally.checkot) (names daily-wage workers) | 27 | None yet | None | August 2026 |

Three of these started in 2026, so the field is filling up fast. Some do sell a paid part. The store does not
show how many people buy it.

I also read about 1,500 reviews of Self Attendance. Only a few mention labour or daily work, so most of its
users are probably staff on a monthly salary. A day worker is still not served well. But the two apps that name
day workers have almost no users, so I would not bet on them paying.

At least six teams have also built a voice version of this idea, for example
[Haazri](https://github.com/pansariabhijay-source/haazri) and
[SPEAKCOUNT](https://github.com/talluriudaykiran1604/SPEAKCOUNT). I found no store release for any of them.

## 2. Is a notebook good enough?

- **USA:** 64 of 100 day labourers in Colorado write down their days and hours
  ([411 people asked, 2016-17](https://alightnet.org/wp-content/uploads/2019/12/Wage-Theft-Long-Version-2.pdf)).
  Still, [62 of 100 had lost pay](https://www.du.edu/news/professors-research-investigates-wage-theft-among-colorado-day-laborers) at some time.
- **India:** I found no count. In [brick kilns in Punjab](https://www.antislavery.org/wp-content/uploads/2017/09/Slavery-In-Indias-Brick-Kilns-The-Payment-System.pdf)
  some workers keep their own count and some do not, and the owner may not accept it.

## 3. How often does pay go wrong?

It depends on the group, the year and the question asked. I had guessed 15 to 40 of every 100.

| Who | What they said |
|---|---|
| 236 building workers in Delhi and Bengaluru, 2022 ([Population Council](https://knowledgecommons.popcouncil.org/cgi/viewcontent.cgi?article=2795&context=departments_sbsr-pgy)) | 80 of 100 always paid on time. 96 never had pay held back. The authors say these sites cannot speak for the whole industry |
| Building workers under small contractors, same cities ([NBER](https://www.nber.org/papers/w32912)) | About 10 of 100 had late pay |
| Over 17,000 migrant building workers around Delhi, 2019-20 (quoted in the same paper) | 18 of 100 did not get the pay that was agreed |
| Migrant building workers from south Rajasthan, 2008 ([Jain and Sharma](https://journals.sagepub.com/doi/abs/10.1177/0260107918776569)) | About two-thirds had a big pay dispute in the past year |

## 4. A record does not fix the hard part

- **The law already puts the proof on the employer** ([Code on Wages, section 59](https://prsindia.org/files/bills_acts/bills_parliament/2019/Code%20on%20Wages,%202019.pdf)).
  There is an exception for farms and homes with up to five workers. I could not check exactly what it covers.
- **What workers often lack is the employer.** In the Colorado survey only 21 of 100 had the employer's contact
  details, and 13 had the address.
- **A free helpline already does the hard part.** India Labourline had 57,000 cases by June 2026. It solved 22,000
  and got ₹70 crore back ([Aajeevika Bureau](https://aajeevika.org/what-we-do-program/)).

## 5. Who pays for apps like this?

- **India:** some staff buy extras in Self Attendance. I found no app that day workers pay for.
- **USA:** [HoursTracker](https://apps.apple.com/us/app/336456412) has sold a paid version for years, to people paid by the hour.
- **China:** [Yupao](https://m.36kr.com/p/3634825593029641) has 11 crore registered users and earns from matching workers with
  jobs. Some workers [complain](https://tousu.sina.com.cn/complaint/view/17368397372) about paying to contact employers.
- **USA and Australia:** the apps made for day labourers and low-paid workers were paid for by
  [worker groups](https://www.artsy.net/article/artsy-editorial-this-artist-designed-app-helps-day-laborers-fight-wage-theft) and
  [the government](https://www.fairwork.gov.au/sites/default/files/2024-10/office-of-the-fair-work-ombudsman-annual-report-2023-24.pdf).

## What this does to the sandbox result

I ran the test again with the new facts, one at a time. The original result was not changed.

| What I changed | Passes in | Left without a good option |
|---|---|---|
| Nothing (the main test) | 92% of repeats | 61%, or 1.1 crore people |
| Free apps get one point more from both scorers | 65% | 56%, or 98 lakh |
| 64 of 100 are well served by their own notes | 0% | 33%, or 61 lakh |
| Only 10 to 20 of 100 have the problem | 92% | 61%, or 61 lakh |

By the sandbox's own rule the free apps alone do not stop the idea. I stop it because of the money. The last row
still passes because the rule compares people left out with people served. It does not count how many have the problem.

## The lesson for the next idea

**Look for rivals first, on the store pages themselves.** A missed rival makes an idea look better than it is. And
start from what people already pay for, not only from what they need.

Apart from the store pages, I read these sources through web search results, which show only parts of a page.
