#!/usr/bin/env python3
"""
Test script to verify database connection and embedding generation
"""

import sys
import json

def test_imports():
    """Test if all required packages are installed"""
    print("Testing imports...")
    try:
        import flask
        print("✓ Flask installed")
    except ImportError:
        print("✗ Flask not installed. Run: pip install flask")
        return False
    
    try:
        import nzpy
        print("✓ nzpy installed")
    except ImportError:
        print("✗ nzpy not installed. Run: pip install nzpy")
        return False
    
    try:
        import numpy
        print("✓ NumPy installed")
    except ImportError:
        print("✗ NumPy not installed. Run: pip install numpy")
        return False
    
    try:
        from sentence_transformers import SentenceTransformer
        print("✓ sentence-transformers installed")
    except ImportError:
        print("✗ sentence-transformers not installed. Run: pip install sentence-transformers")
        return False
    
    return True

def test_embedding_model():
    """Test if the embedding model can be loaded"""
    print("\nTesting embedding model...")
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('all-MiniLM-L6-v2')
        print("✓ Embedding model loaded successfully")
        
        # Test embedding generation
        test_text = "This is a test sentence."
        embedding = model.encode(test_text)
        print(f"✓ Generated embedding with {len(embedding)} dimensions")
        return True
    except Exception as e:
        print(f"✗ Error loading embedding model: {str(e)}")
        return False

def test_database_connection():
    """Test database connection with user-provided credentials"""
    print("\nTesting database connection...")
    print("Please provide your database credentials:")
    
    config = {}
    config['host'] = input("Host: ").strip()
    config['port'] = input("Port (default 5480): ").strip() or "5480"
    config['username'] = input("Username: ").strip()
    config['password'] = input("Password: ").strip()
    config['database'] = input("Database: ").strip()
    config['schema'] = input("Schema: ").strip()
    config['tablename'] = input("Table Name: ").strip()
    
    try:
        import nzpy
        conn = nzpy.connect(
            host=config['host'],
            port=int(config['port']),
            user=config['username'],
            password=config['password'],
            database=config['database'],
            securityLevel=0
        )
        print("✓ Database connection successful")
        
        # Test table access
        cursor = conn.cursor()
        query = f"SELECT COUNT(*) FROM {config['schema']}.{config['tablename']}"
        cursor.execute(query)
        count = cursor.fetchone()[0]
        print(f"✓ Table accessible. Found {count} records")
        
        # Test if embeddings exist
        query = f"SELECT COUNT(*) FROM {config['schema']}.{config['tablename']} WHERE embedding IS NOT NULL"
        cursor.execute(query)
        embedding_count = cursor.fetchone()[0]
        print(f"✓ Found {embedding_count} records with embeddings")
        
        cursor.close()
        conn.close()
        
        return True
    except Exception as e:
        print(f"✗ Database connection failed: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("=" * 50)
    print("Vector Chat Application - Connection Test")
    print("=" * 50)
    print()
    
    # Test imports
    if not test_imports():
        print("\n❌ Some required packages are missing. Please install them first.")
        sys.exit(1)
    
    # Test embedding model
    if not test_embedding_model():
        print("\n❌ Embedding model test failed.")
        sys.exit(1)
    
    # Ask if user wants to test database connection
    print("\n" + "=" * 50)
    test_db = input("Do you want to test database connection? (y/n): ").strip().lower()
    
    if test_db == 'y':
        if test_database_connection():
            print("\n" + "=" * 50)
            print("✅ All tests passed! Your setup is ready.")
            print("=" * 50)
        else:
            print("\n" + "=" * 50)
            print("⚠️  Database connection failed. Please check your credentials.")
            print("=" * 50)
    else:
        print("\n" + "=" * 50)
        print("✅ Package tests passed! Skipping database test.")
        print("=" * 50)

if __name__ == "__main__":
    main()

# Made with Bob
