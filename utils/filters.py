"""
Sistema de filtros avançados para produtos e ofertas
"""

from typing import List, Dict, Any, Optional, Callable
import re
from datetime import datetime
from dataclasses import dataclass
from enum import Enum

class FilterOperator(Enum):
    """Operadores de comparação para filtros"""
    EQUALS = "eq"
    NOT_EQUALS = "ne"
    GREATER_THAN = "gt"
    GREATER_EQUAL = "gte"
    LESS_THAN = "lt"
    LESS_EQUAL = "lte"
    CONTAINS = "contains"
    NOT_CONTAINS = "not_contains"
    STARTS_WITH = "starts_with"
    ENDS_WITH = "ends_with"
    REGEX = "regex"
    IN = "in"
    NOT_IN = "not_in"

@dataclass
class FilterRule:
    """Regra de filtro individual"""
    field: str
    operator: FilterOperator
    value: Any
    case_sensitive: bool = False
    
    def apply(self, item: Dict[str, Any]) -> bool:
        """Aplica a regra de filtro a um item"""
        field_value = item.get(self.field)
        
        if field_value is None:
            return False
        
        # Conversão de tipos para comparação
        if self.operator in [FilterOperator.GREATER_THAN, FilterOperator.GREATER_EQUAL,
                            FilterOperator.LESS_THAN, FilterOperator.LESS_EQUAL]:
            try:
                field_value = float(field_value)
                compare_value = float(self.value)
            except (ValueError, TypeError):
                return False
        elif self.operator in [FilterOperator.CONTAINS, FilterOperator.NOT_CONTAINS,
                              FilterOperator.STARTS_WITH, FilterOperator.ENDS_WITH]:
            field_value = str(field_value)
            compare_value = str(self.value)
            if not self.case_sensitive:
                field_value = field_value.lower()
                compare_value = compare_value.lower()
        else:
            compare_value = self.value

        # Aplicar operação
        if self.operator == FilterOperator.EQUALS:
            return type(field_value) == type(compare_value) and field_value == compare_value
        elif self.operator == FilterOperator.NOT_EQUALS:
            return type(field_value) == type(compare_value) and field_value != compare_value
        elif self.operator == FilterOperator.GREATER_THAN:
            return isinstance(field_value, float) and isinstance(compare_value, float) and field_value > compare_value
        elif self.operator == FilterOperator.GREATER_EQUAL:
            return isinstance(field_value, float) and isinstance(compare_value, float) and field_value >= compare_value
        elif self.operator == FilterOperator.LESS_THAN:
            return isinstance(field_value, float) and isinstance(compare_value, float) and field_value < compare_value
        elif self.operator == FilterOperator.LESS_EQUAL:
            return isinstance(field_value, float) and isinstance(compare_value, float) and field_value <= compare_value
        elif self.operator == FilterOperator.CONTAINS:
            return isinstance(field_value, str) and isinstance(compare_value, str) and compare_value in field_value
        elif self.operator == FilterOperator.NOT_CONTAINS:
            return isinstance(field_value, str) and isinstance(compare_value, str) and compare_value not in field_value
        elif self.operator == FilterOperator.STARTS_WITH:
            return isinstance(field_value, str) and isinstance(compare_value, str) and field_value.startswith(compare_value)
        elif self.operator == FilterOperator.ENDS_WITH:
            return isinstance(field_value, str) and isinstance(compare_value, str) and field_value.endswith(compare_value)
        elif self.operator == FilterOperator.REGEX:
            try:
                pattern = re.compile(str(self.value), re.IGNORECASE if not self.case_sensitive else 0)
                return bool(pattern.search(str(field_value)))
            except re.error:
                return False
        elif self.operator == FilterOperator.IN:
            return isinstance(compare_value, (list, set, tuple)) and field_value in compare_value
        elif self.operator == FilterOperator.NOT_IN:
            return isinstance(compare_value, (list, set, tuple)) and field_value not in compare_value
        return False

class ProductFilter:
    """Sistema de filtros para produtos"""
    
    def __init__(self):
        self.rules: List[FilterRule] = []
        self.custom_filters: List[Callable] = []
    
    def add_rule(self, field: str, operator: FilterOperator, value: Any, case_sensitive: bool = False) -> 'FilterBuilder':
        """Adiciona uma regra de filtro"""
        rule = FilterRule(field, operator, value, case_sensitive)
        self.rules.append(rule)
        return self
    
    def add_custom_filter(self, filter_func: Callable[[Dict[str, Any]], bool]) -> 'FilterBuilder':
        """Adiciona filtro customizado"""
        self.custom_filters.append(filter_func)
        return self
    
    def clear(self) -> 'FilterBuilder':
        """Limpa todos os filtros"""
        self.rules.clear()
        self.custom_filters.clear()
        return self
    
    def apply(self, products: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Aplica todos os filtros aos produtos"""
        filtered_products = []
        
        for product in products:
            # Verifica regras básicas
            passes_rules = all(rule.apply(product) for rule in self.rules)
            
            # Verifica filtros customizados
            passes_custom = all(filter_func(product) for filter_func in self.custom_filters)
            
            if passes_rules and passes_custom:
                filtered_products.append(product)
        
        return filtered_products
    
    def count(self, products: List[Dict[str, Any]]) -> int:
        """Conta quantos produtos passam nos filtros"""
        return len(self.apply(products))

class PresetFilters:
    """Filtros pré-definidos para casos comuns"""
    
    @staticmethod
    def price_range(min_price: Optional[float] = None, max_price: Optional[float] = None) -> ProductFilter:
        """Filtro por faixa de preço"""
        filter_obj = ProductFilter()
        
        if min_price is not None:
            filter_obj.add_rule('price', FilterOperator.GREATER_EQUAL, min_price)
        
        if max_price is not None:
            filter_obj.add_rule('price', FilterOperator.LESS_EQUAL, max_price)
        
        return filter_obj
    
    @staticmethod
    def discount_range(min_discount: Optional[float] = None, max_discount: Optional[float] = None) -> ProductFilter:
        """Filtro por faixa de desconto"""
        filter_obj = ProductFilter()
        
        if min_discount is not None:
            filter_obj.add_rule('discount_percentage', FilterOperator.GREATER_EQUAL, min_discount)
        
        if max_discount is not None:
            filter_obj.add_rule('discount_percentage', FilterOperator.LESS_EQUAL, max_discount)
        
        return filter_obj
    
    @staticmethod
    def promotions_only() -> ProductFilter:
        """Apenas produtos em promoção"""
        return ProductFilter().add_rule('is_promotion', FilterOperator.EQUALS, True)
    
    @staticmethod
    def by_site(sites: List[str]) -> ProductFilter:
        """Filtro por sites específicos"""
        return ProductFilter().add_rule('site', FilterOperator.IN, [site.lower() for site in sites])
    
    @staticmethod
    def by_keywords(keywords: List[str], match_all: bool = False) -> ProductFilter:
        """Filtro por palavras-chave no título"""
        filter_obj = ProductFilter()
        
        if match_all:
            # Todas as palavras devem estar presentes
            def all_keywords_filter(product):
                title = product.get('title', '').lower()
                return all(keyword.lower() in title for keyword in keywords)
            
            filter_obj.add_custom_filter(all_keywords_filter)
        else:
            # Pelo menos uma palavra deve estar presente
            def any_keyword_filter(product):
                title = product.get('title', '').lower()
                return any(keyword.lower() in title for keyword in keywords)
            
            filter_obj.add_custom_filter(any_keyword_filter)
        
        return filter_obj
    
    @staticmethod
    def category_classifier(product: Dict[str, Any]) -> str:
        """Classifica produto em categoria baseado no título"""
        title = product.get('title', '').lower()
        
        # Mapeamento de palavras-chave para categorias
        categories = {
            'smartphone': ['smartphone', 'celular', 'iphone', 'galaxy', 'xperia', 'lg', 'motorola'],
            'notebook': ['notebook', 'laptop', 'macbook', 'thinkpad', 'dell', 'hp', 'asus'],
            'tablet': ['tablet', 'ipad', 'tab ', 'slate'],
            'fone': ['fone', 'headphone', 'earphone', 'airpods', 'earbud'],
            'smartwatch': ['smartwatch', 'watch', 'relógio', 'apple watch'],
            'monitor': ['monitor', 'tela', 'display'],
            'tv': ['tv', 'televisão', 'smart tv'],
            'tenis': ['tênis', 'tenis', 'sapato', 'calçado', 'nike', 'adidas'],
            'casa': ['casa', 'eletrodoméstico', 'geladeira', 'fogão', 'micro'],
            'roupa': ['camisa', 'blusa', 'vestido', 'calça', 'shorts']
        }
        
        for category, keywords in categories.items():
            if any(keyword in title for keyword in keywords):
                return category
        
        return 'outros'
    
    @staticmethod
    def by_category(categories: List[str]) -> ProductFilter:
        """Filtro por categorias automaticamente detectadas"""
        def category_filter(product):
            detected_category = PresetFilters.category_classifier(product)
            return detected_category in [cat.lower() for cat in categories]
        
        return ProductFilter().add_custom_filter(category_filter)
    
    @staticmethod
    def high_value_deals(min_price: float = 100, min_discount: float = 20) -> ProductFilter:
        """Ofertas de alto valor (preço alto + desconto alto)"""
        return ProductFilter().add_rule('price', FilterOperator.GREATER_EQUAL, min_price)\
                             .add_rule('discount_percentage', FilterOperator.GREATER_EQUAL, min_discount)\
                             .add_rule('is_promotion', FilterOperator.EQUALS, True)
    
    @staticmethod
    def recent_products(hours: int = 24) -> ProductFilter:
        """Produtos coletados recentemente"""
        def recent_filter(product):
            scraped_at = product.get('scraped_at')
            if not scraped_at:
                return False
            
            try:
                scraped_time = datetime.fromisoformat(scraped_at.replace('Z', '+00:00'))
                now = datetime.now()
                time_diff = (now - scraped_time.replace(tzinfo=None)).total_seconds() / 3600
                return time_diff <= hours
            except (ValueError, AttributeError):
                return False
        
        return ProductFilter().add_custom_filter(recent_filter)

class FilterBuilder:
    """Builder pattern para criar filtros complexos"""
    
    def __init__(self):
        self.filter = ProductFilter()
    
    def price_between(self, min_price: float, max_price: float):
        """Preço entre valores"""
        self.filter.add_rule('price', FilterOperator.GREATER_EQUAL, min_price)
        self.filter.add_rule('price', FilterOperator.LESS_EQUAL, max_price)
        return self
    
    def min_price(self, price: float):
        """Preço mínimo"""
        self.filter.add_rule('price', FilterOperator.GREATER_EQUAL, price)
        return self
    
    def max_price(self, price: float):
        """Preço máximo"""
        self.filter.add_rule('price', FilterOperator.LESS_EQUAL, price)
        return self
    
    def min_discount(self, discount: float):
        """Desconto mínimo"""
        self.filter.add_rule('discount_percentage', FilterOperator.GREATER_EQUAL, discount)
        return self
    
    def contains_text(self, text: str, field: str = 'title'):
        """Contém texto específico"""
        self.filter.add_rule(field, FilterOperator.CONTAINS, text)
        return self
    
    def from_sites(self, sites: List[str]):
        """De sites específicos"""
        self.filter.add_rule('site', FilterOperator.IN, [site.lower() for site in sites])
        return self
    
    def promotions_only(self):
        """Apenas promoções"""
        self.filter.add_rule('is_promotion', FilterOperator.EQUALS, True)
        return self
    
    def in_categories(self, categories: List[str]):
        """Em categorias específicas"""
        def category_filter(product):
            detected_category = PresetFilters.category_classifier(product)
            return detected_category in [cat.lower() for cat in categories]
        
        self.filter.add_custom_filter(category_filter)
        return self
    
    def custom(self, filter_func: Callable[[Dict[str, Any]], bool]):
        """Filtro customizado"""
        self.filter.add_custom_filter(filter_func)
        return self
    
    def build(self) -> ProductFilter:
        """Constrói o filtro final"""
        return self.filter

# Instância global para facilitar uso
filter_builder = FilterBuilder()