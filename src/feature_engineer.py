import json 
import pandas as pd
import re 
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer

nltk.download('vader_lexicon')

class FeatureExtraction():
    
    def __init__(self):
        self.analyzer = SentimentIntensityAnalyzer()

    def load_json(self,filename='Data/raw/linkedin_post_raw.json'):
        try:
            with open(filename,'r',encoding='utf-8') as f:
                json_values=json.load(f)
            return json_values
        except Exception as e:
            print(f"the exception is {e}")

    def extract_post_data(self,data_list):
        if isinstance(data_list, dict):
            data_list = [data_list]
        row=[]
        for data in data_list:

            post={
                "post_id":data.get("post_id"),
                "author":data.get("author"),
                "post_text":data.get("post_text"," "),
                "hashtags": ",".join(data.get("hashtags", [])),
                "reactions": data.get("engagement", {}).get("reactions", 0),
                "comments_count": data.get("engagement", {}).get("comments", 0),
                "reposts": data.get("engagement", {}).get("reposts", 0),
                "has_image": int(bool(data.get("has_image"))),
                "has_video": int(bool(data.get("has_video"))),
            }
            row.append(post)
        return pd.DataFrame(row)
    
    def extract_comments(self,data):
        comments = data.get("comments", [])
        if not comments:
            return pd.DataFrame()
        df_comments = pd.DataFrame(comments)
        return df_comments
        
    def clean_data(self,text):
        if not isinstance(text, str):
            return ""
        text=re.sub(r"http\S+|www\S+"," ",text)
        text = re.sub(r"[^\w\s,.!?]", "", text)#removing the emoji
        text = re.sub(r"\s+", " ", text)
        text = text.strip().lower()
        return text
    
    def sentiment_extraction(self,text):
        if not isinstance(text, str):
            return 0.0, "neutral"
        score = self.analyzer.polarity_scores(text)['compound']
        if score <= -0.05:
            label = "negative"
        elif score >= 0.05:
            label = "positive"
        else:
            label = "neutral"
        return score, label
    
    def extract_advanced_features(self, data_df):
        """Extract advanced features from posts"""
        
        # Apply to each row
        for idx, row in data_df.iterrows():
            text = row['post_text']
            
            # Text characteristics
            data_df.at[idx, 'word_count'] = len(text.split())
            data_df.at[idx, 'char_count'] = len(text)
            data_df.at[idx, 'line_breaks'] = text.count('\n')
            data_df.at[idx, 'emoji_count'] = len(re.findall(r'[^\w\s,.]', text))
            
            # Content type
            data_df.at[idx, 'has_question'] = int('?' in text)
            data_df.at[idx, 'has_exclamation'] = int('!' in text)
            data_df.at[idx, 'has_numbers'] = int(bool(re.search(r'\d', text)))
            data_df.at[idx, 'has_call_to_action'] = int(any(word in text.lower() for word in 
                ['vote', 'apply', 'join', 'discover', 'grab', 'buy', 'shop', 'get', 'learn', 'register']))
            
            # Grant amount
            grant_match = re.search(r'\$\s*([\d,]+)', text)
            data_df.at[idx, 'grant_amount'] = int(grant_match.group(1).replace(',', '')) if grant_match else 0
        
        # Engagement metrics
        data_df['total_engagement'] = data_df['reactions'] + data_df['comments_count'] + data_df['reposts']
        data_df['comment_rate'] = data_df.apply(
            lambda row: (row['comments_count'] / row['reactions'] * 100) if row['reactions'] > 0 else 0,
            axis=1
        )
        data_df['repost_rate'] = data_df.apply(
            lambda row: (row['reposts'] / row['reactions'] * 100) if row['reactions'] > 0 else 0,
            axis=1
        )
        
        return data_df
    
    def ICP_analysis(self,comments_df):

        ICP = {
            "roles": ["Marketing", "Growth", "Product", "Brand","Consultant"],
            "seniority": ["Manager", "Director", "Head", "Leader"],
            "industries": ["SaaS", "AI", "Technology", "Data","Research"]
        }

        def Icp_score(title):
            score=0
            title_lower=title.lower()
            if any(r.lower() in title_lower for r in ICP["roles"]):
                score += 1
            if any(s.lower() in title_lower for s in ICP["seniority"]):
                score += 1
            if any(i.lower() in title_lower for i in ICP["industries"]):
                score += 1
            return score
        comments_df["Icp_score"]=comments_df["title"].apply(Icp_score)
        comments_df["icp_relevenace"]=comments_df["Icp_score"].apply(
            lambda x:"High" if x>=2 else ("Medium" if x==1 else "Low")
        )
        return comments_df


if __name__== '__main__':
    feature=FeatureExtraction()

    data= feature.load_json()
    data_df=feature.extract_post_data(data)
    comments_df=feature.extract_comments(data)
     
    data_df["cleaned_text"]=data_df["post_text"].apply(feature.clean_data)
    comments_df["cleaned_comment"]=comments_df["comment_text"].apply(feature.clean_data)
    
    data_df[["sentiment_scores","sentiment_label"]]=data_df["post_text"].apply(lambda x: pd.Series(feature.sentiment_extraction(x)))
    comments_df[["sentiment_scores","sentiment_label"]]=comments_df["comment_text"].apply(lambda x:pd.Series(feature.sentiment_extraction(x)))
    #print(comments_df[["comment_text","sentiment_label"]])
    data_df=feature.extract_advanced_features(data_df)
    avg_sentiment = comments_df['sentiment_scores'].mean()
    sentiment_distribution = comments_df['sentiment_label'].value_counts(normalize=True) * 100
    comments_df=feature.ICP_analysis(comments_df)
    comments_df.to_csv("Data/processed/audience_icp.csv", index=False)
    data_df.to_csv("Data/processed/post_data.csv",index=False)