#!/usr/bin/env python3
"""
Testes unitários para o sistema de filtros - Versão 2
"""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.filters import ProductFilter, FilterOperator, PresetFilters

class TestProductFilterUnit:
    """Testes unitários para a classe ProductFilter"""
    
    def test_equals_filter_unit(self):
        """Testa filtro de igualdade"""
        filter_obj = ProductFilter()
        filter_obj.add_rule('site', FilterOperator.EQUALS, 'Amazon')
        
        products = [
            {'site': 'Amazon', 'title': 'Produto 1'},
            {'site': 'MercadoLivre', 'title': 'Produto 2'},
            {'site': 'Amazon', 'title': 'Produto 3'}
        ]
        
        result = filter_obj.apply(products)
        assert len(result) == 2
        assert all(p['site'] == 'Amazon' for p in result)
    
    def test_greater_than_filter_unit(self):
        """Testa filtro maior que"""
        filter_obj = ProductFilter()
        filter_obj.add_rule('price', FilterOperator.GREATER_THAN, 100)
        
        products = [
            {'price': 50, 'title': 'Produto 1'},
            {'price': 150, 'title': 'Produto 2'},
            {'price': 200, 'title': 'Produto 3'}
        ]
        
        result = filter_obj.apply(products)
        assert len(result) == 2
        assert all(p['price'] > 100 for p in result)
    
    def test_contains_filter_unit(self):
        """Testa filtro de conteúdo"""
        filter_obj = ProductFilter()
        filter_obj.add_rule('title', FilterOperator.CONTAINS, 'smartphone')
        
        products = [
            {'title': 'Smartphone Samsung'},
            {'title': 'Notebook Dell'},
            {'title': 'iPhone smartphone'}
        ]
        
        result = filter_obj.apply(products)
        assert len(result) == 2
        assert all('smartphone' in p['title'].lower() for p in result)

def run_unit_tests():
    """Executa testes unitários"""
    print("Executando testes unitários...\n")
    
    import subprocess
    result = subprocess.run([
        'python', '-m', 'pytest', __file__, '-v', '--tb=short'
    ], capture_output=True, text=True)
    
    print(result.stdout)
    if result.stderr:
        print("Erros:")
        print(result.stderr)
    
    return result.returncode == 0

if __name__ == "__main__":
    success = run_unit_tests()
    if success:
        print("OK - Testes unitários passaram!")
    else:
        print("ERRO - Alguns testes unitários falharam!")
        exit(1)