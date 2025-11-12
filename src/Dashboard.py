import streamlit as st
import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt

st.title("Klarna Post Analysis")


def read_post_data(path="Data/output/post_performance_ranking.csv"):
    if not os.path.exists(path):
        st.error(f"file not found {path}")
    df=pd.read_csv(path)
    return df

def load_comments(path="data/processed/audience_icp.csv"):
    if not os.path.exists(path):
        st.error(f"file path not found {path}")
        return pd.DataFrame()
    return pd.read_csv(path)


def show_top_metrics(df):
    if df.empty:
        st.write("NO post data to show")
    top=df.loc[df["performance_rank"]==1].iloc[0]
    col1, col2, col3 = st.columns(3)
    col1.metric("Top post score", f"{top['performance_score']:.3f}")
    col2.metric("Reactions", int(top['reactions']))
    col3.metric("Reposts", int(top['reposts']))

def plot_performance_bar(df):
    if df.empty: 
        return
  
    df_sorted = df.sort_values("performance_rank")
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(range(len(df_sorted)), df_sorted['performance_score'])
    ax.set_xticks(range(len(df_sorted)))
    labels = df_sorted['post_id'].astype(str).tolist()
    ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=8)
    ax.set_ylabel("Performance score")
    ax.set_title("Post performance (higher = better)")
    col1, col2, col3 = st.columns([1, 3, 1])   
    with col2:
        st.pyplot(fig, use_container_width=False)

def plot_sentiment_vs_engagement(df):
    if df.empty:
        return
    fig, ax = plt.subplots(figsize=(6,4))
    ax.scatter(df['sentiment_scores'], df['total_engagement'])
    ax.set_xlabel("Sentiment score")
    ax.set_ylabel("Total engagement")
    ax.set_title("Sentiment vs Total engagement")
    col1, col2, col3 = st.columns([1, 3, 1])   
    with col2:
        st.pyplot(fig, use_container_width=False)


def show_posts_table(df, n=5):
    if df.empty:
        return
    cols_to_show = ['performance_rank','reactions','sentiment_score','total_engagement','performance_score','post_text']
    columns = [c for c in cols_to_show if c in df.columns]
    st.dataframe(df.sort_values('performance_rank').loc[:, columns].head(n), height=400)

def show_comments_summary(comments_df):
    if comments_df.empty:
        st.info("No comment/ICP data available.")
        return
    st.subheader("Comment sentiment distribution")
    dist = comments_df['sentiment_label'].value_counts(normalize=True) * 100
    st.write(dist.to_frame("percent"))

    st.subheader("ICP relevance counts")
    icp = comments_df['icp_relevenace'].value_counts()
    st.write(icp.to_frame("count"))



st.set_page_config(page_title="LinkedIn Post Performance", layout="wide")

st.title("LinkedIn Post Performance — Wavess MVP")
st.write("Prototype: ranks posts by a performance score and shows audience sentiment / ICP for the target post.")

st.sidebar.header("Controls")
show_top_n = st.sidebar.slider("Show top N posts in table", 1, 13, 5)
show_target_only = st.sidebar.checkbox("Highlight target post only", value=False)
post_df=read_post_data()
comments_df = load_comments()


st.header("Summary")
if not post_df.empty:
    mean_sent = post_df['sentiment_scores'].mean()
    mean_perf = post_df['performance_score'].mean()
    st.write(f"- Average sentiment score (all posts): **{mean_sent:.3f}**")
    st.write(f"- Average performance score (all posts): **{mean_perf:.3f}**")
    pct_top3 = (post_df['performance_rank'] <= 3).sum() / len(post_df) * 100
    st.write(f"- Percent posts in top 3: **{pct_top3:.1f}%**")
else:
    st.info("Post data not loaded. Check CSV path.")

st.header("Target Post Overview")

if not post_df.empty:
    target_post = post_df.iloc[2]
    with st.expander("View full post text"):
        st.write(target_post["post_text"])

    st.markdown(f"**Author:** {target_post['author']}")
    st.markdown(f"**Reactions:** {int(target_post['reactions'])} | **Comments:** {int(target_post['comments_count'])} | **Reposts:** {int(target_post['reposts'])}")
    st.markdown(f"**Sentiment:** {target_post['sentiment_label']} ({target_post['sentiment_scores']:.2f})")
    st.markdown(f"**Performance Score:** {target_post['performance_score']:.3f}")

    st.progress(float(target_post['performance_score']))

st.header("ICP Audience Analysis")

if comments_df.empty:
    st.info("No comment or ICP data available for this post.")
else:
    col1, col2 = st.columns(2)

    
    with col1:
        st.subheader("ICP Score Distribution")
        score_counts = comments_df["Icp_score"].value_counts().sort_index()
        st.bar_chart(score_counts)

   
    with col2:
        st.subheader("ICP Relevance Breakdown")
        relevance_counts = comments_df["icp_relevenace"].value_counts()
        st.write(relevance_counts)
        st.pyplot(relevance_counts.plot.pie(autopct="%1.1f%%", figsize=(3,3)).get_figure())

  
    st.subheader("Detailed ICP Comment Data")
    st.dataframe(
        comments_df[["author", "Icp_score", "icp_relevenace", "sentiment_label", "comment_text"]],
        use_container_width=False,
        height=300
    )

st.header("Performance ranking")
show_top_metrics(post_df)
plot_performance_bar(post_df)
plot_sentiment_vs_engagement(post_df)


st.subheader("Posts table (ranked)")
show_posts_table(post_df, n=show_top_n)


 