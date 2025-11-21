"""
Portfolio Manager - Handles loading and managing portfolio data.
"""

import pandas as pd
from typing import List, Dict
import os


class PortfolioManager:
    """Manages portfolio data from CSV files."""
    
    def __init__(self, csv_path: str = "data/portfolio.csv"):
        """
        Initialize portfolio manager.
        
        Args:
            csv_path: Path to the portfolio CSV file
        """
        self.csv_path = csv_path
        self.df = None
        
    def load_portfolio(self) -> pd.DataFrame:
        """
        Load portfolio data from CSV file.
        
        Returns:
            DataFrame containing portfolio data
        """
        if not os.path.exists(self.csv_path):
            raise FileNotFoundError(f"Portfolio file not found: {self.csv_path}")
        
        self.df = pd.read_csv(self.csv_path)
        print(f"Loaded {len(self.df)} portfolio items from {self.csv_path}")
        return self.df
    
    def get_portfolio_items(self) -> List[Dict]:
        """
        Get portfolio items formatted for vector store.
        
        Returns:
            List of dictionaries with content and metadata
        """
        if self.df is None:
            self.load_portfolio()
        
        items = []
        for _, row in self.df.iterrows():
            item = {
                'content': row['content'],
                'metadata': {
                    'title': row['title'],
                    'category': row['category'],
                    'skills': row['skills'] if isinstance(row['skills'], str) else '',  # Keep as string for ChromaDB
                    'type': row['type']
                }
            }
            items.append(item)
        
        return items
    
    def add_portfolio_item(
        self,
        title: str,
        category: str,
        skills: List[str],
        item_type: str,
        content: str
    ):
        """
        Add a new portfolio item to the CSV.
        
        Args:
            title: Title of the portfolio item
            category: Category (e.g., Web Development, Machine Learning)
            skills: List of skills
            item_type: Type (project or experience)
            content: Detailed description
        """
        new_row = {
            'title': title,
            'category': category,
            'skills': ','.join(skills),
            'type': item_type,
            'content': content
        }
        
        if self.df is None:
            self.load_portfolio()
        
        self.df = pd.concat([self.df, pd.DataFrame([new_row])], ignore_index=True)
        self.df.to_csv(self.csv_path, index=False)
        print(f"Added new portfolio item: {title}")
    
    def get_skills_list(self) -> List[str]:
        """Get unique list of all skills in portfolio."""
        if self.df is None:
            self.load_portfolio()
        
        all_skills = []
        for skills_str in self.df['skills']:
            if isinstance(skills_str, str):
                all_skills.extend([s.strip() for s in skills_str.split(',')])
        
        return sorted(list(set(all_skills)))
    
    def get_categories(self) -> List[str]:
        """Get unique list of all categories."""
        if self.df is None:
            self.load_portfolio()
        
        return sorted(self.df['category'].unique().tolist())
    
    def filter_by_category(self, category: str) -> List[Dict]:
        """Get portfolio items filtered by category."""
        if self.df is None:
            self.load_portfolio()
        
        filtered_df = self.df[self.df['category'] == category]
        
        items = []
        for _, row in filtered_df.iterrows():
            item = {
                'content': row['content'],
                'metadata': {
                    'title': row['title'],
                    'category': row['category'],
                    'skills': row['skills'] if isinstance(row['skills'], str) else '',  # Keep as string for ChromaDB
                    'type': row['type']
                }
            }
            items.append(item)
        
        return items
    
    def filter_by_skills(self, skills: List[str]) -> List[Dict]:
        """Get portfolio items that contain any of the specified skills."""
        if self.df is None:
            self.load_portfolio()
        
        items = []
        for _, row in self.df.iterrows():
            row_skills = [s.strip().lower() for s in row['skills'].split(',') if isinstance(row['skills'], str)]
            if any(skill.lower() in row_skills for skill in skills):
                item = {
                    'content': row['content'],
                    'metadata': {
                        'title': row['title'],
                        'category': row['category'],
                        'skills': row['skills'] if isinstance(row['skills'], str) else '',  # Keep as string for ChromaDB
                        'type': row['type']
                    }
                }
                items.append(item)
        
        return items
    
    def get_summary(self) -> Dict:
        """Get summary statistics about the portfolio."""
        if self.df is None:
            self.load_portfolio()
        
        return {
            'total_items': len(self.df),
            'projects': len(self.df[self.df['type'] == 'project']),
            'experience': len(self.df[self.df['type'] == 'experience']),
            'categories': self.get_categories(),
            'total_skills': len(self.get_skills_list())
        }


# Example usage
if __name__ == "__main__":
    manager = PortfolioManager()
    
    # Load and display portfolio
    manager.load_portfolio()
    
    # Get summary
    summary = manager.get_summary()
    print("\nPortfolio Summary:")
    print(f"Total Items: {summary['total_items']}")
    print(f"Projects: {summary['projects']}")
    print(f"Experience: {summary['experience']}")
    print(f"Categories: {', '.join(summary['categories'])}")
    print(f"Total Unique Skills: {summary['total_skills']}")
    
    # Get items for vector store
    items = manager.get_portfolio_items()
    print(f"\nFormatted {len(items)} items for vector store")
    
    # Show first item
    if items:
        print("\nSample Item:")
        print(f"Title: {items[0]['metadata']['title']}")
        print(f"Category: {items[0]['metadata']['category']}")
        skills_list = items[0]['metadata']['skills'].split(',') if isinstance(items[0]['metadata']['skills'], str) else []
        print(f"Skills: {', '.join(skills_list[:5])}")
