"""
Vector store module for managing portfolio data using ChromaDB.
"""

import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
import uuid
from datetime import datetime


class PortfolioVectorStore:
    """Manages portfolio data in ChromaDB for semantic search."""
    
    def __init__(self, collection_name: str = "portfolio", persist_directory: str = "./chroma_db"):
        """
        Initialize ChromaDB client and collection.
        
        Args:
            collection_name: Name of the ChromaDB collection
            persist_directory: Directory to persist the database
        """
        self.client = chromadb.Client(Settings(
            persist_directory=persist_directory,
            anonymized_telemetry=False
        ))
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection(name=collection_name)
            print(f"Loaded existing collection: {collection_name}")
        except:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": "Portfolio projects and experience"}
            )
            print(f"Created new collection: {collection_name}")
    
    def add_portfolio_item(
        self,
        content: str,
        metadata: Dict,
        item_id: Optional[str] = None
    ) -> str:
        """
        Add a portfolio item to the vector store.
        
        Args:
            content: Text description of the portfolio item
            metadata: Additional metadata (title, skills, category, etc.)
            item_id: Optional custom ID, auto-generated if not provided
            
        Returns:
            ID of the added item
        """
        if item_id is None:
            item_id = str(uuid.uuid4())
        
        # Add timestamp if not present
        if 'timestamp' not in metadata:
            metadata['timestamp'] = datetime.now().isoformat()
        
        self.collection.add(
            documents=[content],
            metadatas=[metadata],
            ids=[item_id]
        )
        
        print(f"Added portfolio item: {item_id}")
        return item_id
    
    def add_multiple_items(self, items: List[Dict]) -> List[str]:
        """
        Add multiple portfolio items at once.
        
        Args:
            items: List of dictionaries with 'content', 'metadata', and optional 'id'
            
        Returns:
            List of IDs for added items
        """
        ids = []
        documents = []
        metadatas = []
        
        for item in items:
            item_id = item.get('id', str(uuid.uuid4()))
            ids.append(item_id)
            documents.append(item['content'])
            
            metadata = item.get('metadata', {})
            if 'timestamp' not in metadata:
                metadata['timestamp'] = datetime.now().isoformat()
            metadatas.append(metadata)
        
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
        print(f"Added {len(ids)} portfolio items")
        return ids
    
    def query_relevant_items(
        self,
        query: str,
        n_results: int = 3,
        filter_metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Query for relevant portfolio items based on job requirements.
        
        Args:
            query: Query text (e.g., job description or requirements)
            n_results: Number of results to return
            filter_metadata: Optional metadata filter
            
        Returns:
            Dictionary with results including documents, metadata, and distances
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results,
            where=filter_metadata
        )
        
        return results
    
    def get_all_items(self) -> Dict:
        """Get all items from the collection."""
        return self.collection.get()
    
    def get_item_by_id(self, item_id: str) -> Optional[Dict]:
        """Get a specific item by ID."""
        try:
            result = self.collection.get(ids=[item_id])
            if result['ids']:
                return {
                    'id': result['ids'][0],
                    'document': result['documents'][0],
                    'metadata': result['metadatas'][0]
                }
        except:
            pass
        return None
    
    def update_item(self, item_id: str, content: str, metadata: Dict):
        """Update an existing portfolio item."""
        self.collection.update(
            ids=[item_id],
            documents=[content],
            metadatas=[metadata]
        )
        print(f"Updated item: {item_id}")
    
    def delete_item(self, item_id: str):
        """Delete a portfolio item by ID."""
        self.collection.delete(ids=[item_id])
        print(f"Deleted item: {item_id}")
    
    def delete_all_items(self):
        """Delete all items from the collection."""
        self.client.delete_collection(self.collection.name)
        print(f"Deleted collection: {self.collection.name}")
    
    def get_collection_stats(self) -> Dict:
        """Get statistics about the collection."""
        all_items = self.collection.get()
        return {
            "total_items": len(all_items['ids']),
            "collection_name": self.collection.name,
            "sample_items": all_items['ids'][:5] if all_items['ids'] else []
        }
    
    def search_by_skills(self, skills: List[str], n_results: int = 5) -> Dict:
        """
        Search for portfolio items that match specific skills.
        
        Args:
            skills: List of skills to search for
            n_results: Number of results to return
            
        Returns:
            Query results
        """
        # Create query from skills
        query = f"Projects and experience with {', '.join(skills)}"
        return self.query_relevant_items(query, n_results)
    
    def format_results_for_email(self, results: Dict) -> List[Dict]:
        """
        Format query results for email generation.
        
        Args:
            results: Raw query results from ChromaDB
            
        Returns:
            List of formatted portfolio items
        """
        formatted = []
        
        if not results['ids'] or not results['ids'][0]:
            return formatted
        
        for i in range(len(results['ids'][0])):
            item = {
                'id': results['ids'][0][i],
                'content': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'relevance_score': 1 - results['distances'][0][i]  # Convert distance to similarity
            }
            formatted.append(item)
        
        return formatted


# Example usage and testing
if __name__ == "__main__":
    # Initialize vector store
    vector_store = PortfolioVectorStore()
    
    # Sample portfolio items
    sample_items = [
        {
            'content': 'Developed a full-stack e-commerce platform using React, Node.js, and MongoDB. Implemented user authentication, payment integration with Stripe, and real-time inventory management. Achieved 99.9% uptime and handled 10K+ daily transactions.',
            'metadata': {
                'title': 'E-commerce Platform',
                'category': 'Web Development',
                'skills': ['React', 'Node.js', 'MongoDB', 'Stripe', 'REST API'],
                'type': 'project'
            }
        },
        {
            'content': 'Built a machine learning model for customer churn prediction using Python, scikit-learn, and TensorFlow. Achieved 87% accuracy and helped reduce customer churn by 23%. Deployed model using Flask API and Docker.',
            'metadata': {
                'title': 'ML Churn Prediction System',
                'category': 'Machine Learning',
                'skills': ['Python', 'Machine Learning', 'TensorFlow', 'scikit-learn', 'Flask', 'Docker'],
                'type': 'project'
            }
        },
        {
            'content': 'Led development of microservices architecture migration for enterprise application. Implemented CI/CD pipelines, Kubernetes orchestration, and monitoring with Prometheus. Reduced deployment time by 70% and improved system scalability.',
            'metadata': {
                'title': 'Microservices Migration',
                'category': 'DevOps',
                'skills': ['Kubernetes', 'Docker', 'CI/CD', 'Microservices', 'AWS', 'Prometheus'],
                'type': 'project'
            }
        },
        {
            'content': '5+ years of experience in full-stack development with expertise in React, Vue.js, Python, and Node.js. Strong background in building scalable web applications, RESTful APIs, and cloud deployment on AWS and Azure.',
            'metadata': {
                'title': 'Full-Stack Developer Experience',
                'category': 'Experience',
                'skills': ['React', 'Vue.js', 'Python', 'Node.js', 'AWS', 'Azure', 'REST API'],
                'type': 'experience'
            }
        },
        {
            'content': 'Created a real-time data analytics dashboard using React, D3.js, and WebSockets. Processed and visualized millions of data points with sub-second latency. Integrated with Elasticsearch for fast data querying.',
            'metadata': {
                'title': 'Analytics Dashboard',
                'category': 'Data Visualization',
                'skills': ['React', 'D3.js', 'WebSockets', 'Elasticsearch', 'Real-time Analytics'],
                'type': 'project'
            }
        }
    ]
    
    # Add sample items
    print("Adding sample portfolio items...")
    vector_store.add_multiple_items(sample_items)
    
    # Get stats
    stats = vector_store.get_collection_stats()
    print(f"\nCollection Stats: {stats}")
    
    # Test query
    print("\n" + "="*50)
    print("Testing semantic search...")
    print("="*50)
    
    test_query = "Looking for someone with React and Node.js experience to build a web application"
    results = vector_store.query_relevant_items(test_query, n_results=3)
    
    print(f"\nQuery: {test_query}")
    print(f"\nTop {len(results['ids'][0])} relevant portfolio items:")
    
    formatted_results = vector_store.format_results_for_email(results)
    for i, item in enumerate(formatted_results, 1):
        print(f"\n{i}. {item['metadata']['title']}")
        print(f"   Relevance: {item['relevance_score']:.2f}")
        print(f"   Skills: {', '.join(item['metadata']['skills'])}")
        print(f"   Content: {item['content'][:100]}...")
