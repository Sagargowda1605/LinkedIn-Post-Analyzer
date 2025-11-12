from feature_engineer import FeatureExtraction
import json 
import pandas as pd

def load_json_files(filename='Data/raw/klarna_post_batch.json'):
        try:
            with open(filename,'r',encoding='utf-8') as f:
                json_values=json.load(f)
            return json_values
        except Exception as e:
            print(f"the exception is {e}")

def compute_performance_score(data_df):
        """Calculate performance score for ranking posts"""
        
        # Normalize engagement (0-1 scale)
        max_engagement = data_df['total_engagement'].max()
        if max_engagement > 0:
            engagement_norm = data_df['total_engagement'] / max_engagement
        else:
            engagement_norm = 0
        
        # Normalize sentiment (-1 to 1 → 0 to 1)
        sentiment_norm = (data_df['sentiment_scores'] + 1) / 2
        
        # Visual content score
        visual_score = (data_df['has_image'] + data_df['has_video']) / 2
        
        # Length optimization (sweet spot: 100-200 words)
        optimal_length = 150
        length_score = 1 - abs(data_df['word_count'] - optimal_length) / optimal_length
        length_score = length_score.clip(lower=0, upper=1)
        
        # Calculate weighted performance score
        data_df['performance_score'] = (
            0.40 * engagement_norm +
            0.30 * sentiment_norm +
            0.15 * visual_score +
            0.15 * length_score
        )
        
        # Add performance rank
        data_df['performance_rank'] = data_df['performance_score'].rank(ascending=False, method='dense').astype(int)
        
        return data_df.sort_values('performance_score', ascending=False)



if __name__=="__main__":
    feature=FeatureExtraction()
    target_post = feature.load_json()         
    other_posts = load_json_files()           

   
    if isinstance(target_post, dict):
        data = [target_post] + other_posts
    else:
        data = target_post + other_posts
    #print(data)
    data_df=feature.extract_post_data(data)
    data_df["cleaned_text"]=data_df["post_text"].apply(feature.clean_data)
    data_df[["sentiment_scores","sentiment_label"]]=data_df["post_text"].apply(lambda x: pd.Series(feature.sentiment_extraction(x)))
    data_df = feature.extract_advanced_features(data_df)
    data_df = compute_performance_score(data_df)
    
    # Save results
    data_df.to_csv("Data/output/post_performance_ranking.csv", index=False)
