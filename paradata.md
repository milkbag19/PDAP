# define a question of interest to you
 - What exhibits does the museum of nature show online, and how often do these exhibits churn?


# design and build a data collection strategy/tool
 - To collect this data, I will explore their online presence to look for and record any exhibit which is shown by them on their website.  I will also look for a master list of all their exhibits to compare against.
 - Easiest way to gather this data is through an http pull script where I collect the data about exhibits from the museum itself, as well as the wayback machine for historical data not included.  this will give me the urls,  where I can determine last modfied and its live status.  
 - Decided on using python as the scripting language due to familiarity of using it for me, and I will be writing the pulled data into a CSV.
 - Sitemap from nature.ca contains a list of both live and offline exhibits, but only going back to 2022.
 - Using the Wayback Machine, I discovered that the URL structure changed for exhibits web pages in 2022 going back to 2010.  For the purposes of this project, only 2022 exhibits and forward will be recorded.
 - Created the python script to first fetch the sitemap file from nature.ca, then formatted the data into a list of dicts for easy CSV writing.  once that list of unique urls is processed, it is saved to the exhibits.csv file.  Next the script pulls all urls that ever responded with a 200 status code from nature.ca under the exhibit url structure "/en/visit-us/whats-on/listing/*" and it is compared against the exhibits list for uniqueness.  The last_modified is also updated if a duplicate is found with a later timestamp of request than the existing record in exhibits.
 - Included some comments in the code to kind of outline my thinking as I wrote it out.  

# collect data and transform it
 - Script is called nature.py and can be found in this repo.
 - Using the sitemap as an intial source of truth, I then used the wayback machine data to figure out the first capture date for any url that it had hit previously.  This allows me to determine when pages were alive (between first capture and last modified) so I can graph out the number of live pages over time.  I had to go back and regenerate the full csv from the data to capture this field.  
 - Hitting these urls over and over slowed down the wayback machine quite a bit, and often returned a nil result, causing me to have to retry the script until success.  
 - I am pretty familiar when it comes to working with APIs, their data and scripting so this was pretty fun to do.  


# build a one-page website to communicate your findings
Website page can be found as nature_exhibits_findings.html with graphs and the like and is hosted at https://milkbag19.github.io/PDAP/src/nature_exhibits_findings.html.
- As I generated each graph from the script and the data, I added it to the website page with a title, a fig number and a small description with my thoughts on it and its implication.
- outline didnt say "good looking" website so its pretty simplistic.
- To see some insights from the data, I included them under each graph on the website html page.


# Other
- I had to change my question a couple times as when it came time to implement the script I found the data I would be getting could not support it.  Eventually I did come up with the one you see on the top and it feels good as I am creating insight the public likely not have access to.  This museum is important to me personally as it was my favourite place to visit as I was very much into fossils and minerals.
- One choice I had to make was wether or not to include data about the exhibit itself (images, description, etc) but decided it was too much for the scope of the question and focused on the data that could actually answer questions and give insights.


