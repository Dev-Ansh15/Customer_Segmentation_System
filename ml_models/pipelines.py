import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

class ClusterPipeline:
    def __init__(self, n_clusters=4):
        self.n_clusters = n_clusters
        self.scaler = StandardScaler()
        # n_init=10 suppresses warning, random_state ensures reproducibility
        self.kmeans = KMeans(n_clusters=self.n_clusters, random_state=42, n_init=10)
        
    def train_predict(self, rfm_df):
        """
        rfm_df: DataFrame with index as customer_id and cols [recency, frequency, monetary]
        """
        # 1. Log Transform to handle skewness
        # Add 1 to avoid log(0) or negative issues if data isn't perfectly cleaned
        rfm_log = np.log(rfm_df[['recency', 'frequency', 'monetary']] + 1)
        
        # 2. Normalize
        rfm_normalized = self.scaler.fit_transform(rfm_log)
        
        # 3. Fit Model
        clusters = self.kmeans.fit_predict(rfm_normalized)
        
        # 4. Assign clusters back to original DF
        rfm_df['cluster'] = clusters
        
        return rfm_df, self.kmeans
    
    def get_segment_names(self, rfm_df):
        """
        Dynamically names clusters based on the centroids' RFM properties.
        Score = Frequency + Monetary - Recency
        """
        summary = rfm_df.groupby('cluster').agg({
            'recency': 'mean',
            'frequency': 'mean',
            'monetary': 'mean'
        })
        
        # Normalizing the summary for scoring
        summary_norm = (summary - summary.min()) / (summary.max() - summary.min())
        
        # Calculate a "Value Score"
        # Higher Frequency & Monetary is good. Higher Recency is bad (so we subtract it).
        summary['score'] = summary_norm['frequency'] + summary_norm['monetary'] - summary_norm['recency']
        
        # Sort clusters by score
        sorted_clusters = summary.sort_values('score', ascending=False).index.tolist()
        
        # Map indices to business names
        # 0 = Best, Last = Worst
        mapping_names = [
            "Champions",        # Best score
            "Loyal Customers",  # 2nd best
            "Potential Loyalists",
            "At Risk",
            "Hibernating",
            "Lost"              # Worst score
        ]
        
        cluster_map = {}
        for i, cluster_id in enumerate(sorted_clusters):
            name = mapping_names[i] if i < len(mapping_names) else f"Segment {i}"
            cluster_map[cluster_id] = name
            
        return rfm_df['cluster'].map(cluster_map)