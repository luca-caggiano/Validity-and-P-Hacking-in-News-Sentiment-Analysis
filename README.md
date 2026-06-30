
## Objective
This is a project I developed as part of the course "Coding for Computational Social Science" I followed during my Master's Degree. The lectures introduced Python and SQL, while the assignment consisted of replicating some parts of the following study:
- Chan, C. et al. (2021). Four best practices for measuring news sentiment using ‘off-the-shelf’ dictionaries: a large-scale p-hacking experiment. Computational Communication Research, 3(1), 1–27. https://doi.org/10.5117/ccr2021.1.001.chan.

The authors conduct a large-scale p-hacking experiment to evaluate the validity of 37 dictionary-based sentiment scores applied to a massive news dataset. The study shows that many unadjusted sentiment scores unintentionally end up measuring article length rather than actual text emotions.

# Structure of the repo
Two main files have been employed to carry out the replication: 
- `main.ipynb` consists of the main code, and includes notes and comments to make the reasoning behind it clearer.
- `my_functions.py` includes the functions created and used in `main.ipynb`. I preferred moving and/or writing them in a separate file to avoid making the main code too confusing and dispersive. This file contains the functions originally developed in `baseline_notebook.ipynb` and two other functions I created to get a score from the lexicons and to create some scatterplots.
**
Code Attribution Note**: The functions used to parse and transform the sentiment dictionaries into  pandas DataFrames were provided by the course instructor as a project baseline. All subsequent functions and analysis workflows were implemented independently. Specifically, these functions are, `load_afinn/bing/nrc_lexicon`, `load_lexicon`, `analyse_afinn/bing/nrc`, `score_phrase`.

`test_paper_files.ipynb` was used to initially check some of the original files used in the paper, which I extracted from the relative repository. In the end, I ended up using only `president_approval.RDS` I had to convert in `.csv` through RStudio.

Since I had to use some code that has not been explained in class, I included a `sources` folder where I saved the sources I took the code from. These showed, for example, how to import the data with Polars, how to tokenize text (idea I later dropped), or a more efficient way to remove punctuation from strings.

I created a virtual environment where I could install all the packages and created a `requirements.txt` file, so that one can easily install all the libraries that has been employed for this project.

I recommend starting from `main.ipynb` and, when new functions are used, checking `my_functions.py`. Other files can be checked at the end, as they are not fundamental to understand the main work.

# Workflow

The project has been divided into two main sections. **Testing dictionaries** and **News Dataset**.

## First part: Testing dictionaries

The first part has been thought as a preparation for the main analysis, i.e. replication of the paper. The code follows the following structure:
- I first tested the score_phrase() function on an artile about USA invasion of Venezuela (`paragraph` variable). 
- Then I visualized lexicons results. In particular, I  compared:
  - the count of positive and negative words.
  - the total scores.
  - the evolution of the sentiments through the text.
  - average scores.
  - emotions detected by "Nrc".

## Second part: News Dataset
In the second part, I carried out the replication:
1. I created a function to extract or create a single score for each lexicon.
   - For "Afinn" and "Bing", this simply mean to extract the appropriate dictionary value from the score_phrase() output.
   - For "Nrc", I computed the score as the difference between positive and negative word count. 
2. Then, I compared average scores to detect any difference in lexicons behavior with respect to the analysis in the first section.
3. In "Main Analysis", I shifted to the real dataset. This, of course, required some data cleaning. In particular:
      - I create two columns that indicated the platform and the media type of the article,  taking advantage of the folder structure.
      - I dropped any irrelevant columns and null texts.
      - Regarding the duplicates, this took some time, since I had to identify patterns in order to avoid removing meaningful contents. For example, I discovered that cells not representing real articles but web scraping errors, or just intros to articles too short to be useful for the analysis, were likely to be too short, too long, or to begin with the same words. I had to create some visualization to figure out anomalies in the distribution of variables.
4. Then I visualized some data features, like the proportion between different media types and the two sources, Google and Twitter.
5. After data cleaning and exploration, I started the real analysis/replication.
     - I again compared the average scores to see if lexicons behavior changed.
      - I computed the correlation matrices as in the paper.
      - I analyzed the correlation between scores and articles length, and implemented score normalization as recommended by the authors to see its consequences.
      - Finally, I tried an easier version of the time series analysis. This was the most complex part in the paper, indeed I couldn't convincingly replicate it because it required knowledge of techniques like the Granger Causality Test. 

In conclusion, my replication shows that the conclusions the authors drew are overall convincing. Different sentiment dictionaries lead to different results. There is some correlation with article length that may distort the scores and normalization reduces this bias. Regarding the correlation between scores and the predictive power of them on presidential approval rate, I've not been able to produce similar results. This is likely due to having used only 3 dictionaries instead of 37, and to the different methodology for time series analysis. 

# Comments on the dataset 
In order to make the replication more credible, I found a dataset similar to that used by Chan et al. This is called [3DLNews2](https://github.com/wm-newslab/3DLNews), and it consists of full texts and other variables. As opposed to that used in the paper, 3DLNews2 includes other types of media beyond newspapers, specifically Tv, broadcast, and radio. 
Since the dataset consist of about 4 millions articles and almost 8 gigabytes, I had to rely on Polars to import it instead of Pandas. This latter was taking too long to import the dataset, so I had to use a faster alternative. 
My original idea was to perform the analysis on the whole dataset, but its size forced me to extract a sample of 10000 articles in order to work with Pandas. For this same reason, I couldn't include the dataset in my Github repo, but I uploaded its reduced and cleaned version (`final_df.csv`).

As written by the authors, the dataset consists of `.jsonl.gz` files organized in folders. In other to get the data in `.csv`, one had to write some code in the terminal, which I show below:

**Code to extract data:**
```
python3 extract_data.py \
--base-dir "path" \
--platforms Google Twitter \
--media-types newspaper radio tv broadcast \
--years {1943..2024} \
--metadata title content publication_date is_news_article
```
This created `.csv` files organized in folders, as the screenshot below shows.:

![Data screenshot](data/screenshot.png)

Regarding the sample, I did not specify a seed, so one can replicate the analysis with different samples from the dataset. An idea, if the computer is powerful enough, is to create a for loop that extract a random sample on each iteration and repeat the analysis. 