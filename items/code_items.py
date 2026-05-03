from typing import Dict, Any, Optional, Callable, List
from dataclasses import dataclass

from items.base_item import Item, ItemType, ItemRarity, ItemStats
from core.code_sandbox import CodeFeature, CodeAnalysis, code_sandbox


class CodeWeapon(Item):
    def __init__(self, item_id: str, name: str, description: str,
                 rarity: ItemRarity, code_snippet: str,
                 function_name: str, stats: ItemStats = None):
        super().__init__(item_id, name, description, ItemType.CODE_WEAPON, rarity, stats)
        self.code_snippet = code_snippet
        self.function_name = function_name
        self._analysis: Optional[CodeAnalysis] = None
        self._compiled_function: Optional[Callable] = None
        self._analyze()
    
    def _analyze(self):
        self._analysis = code_sandbox.analyze_code(self.code_snippet)
        if self._analysis.features:
            self.stats.code_features = self._analysis.features.copy()
        
        if self._analysis.has_recursion:
            self.stats.damage *= 1.2
        if self._analysis.has_iteration:
            self.stats.damage *= 1.1
        if self._analysis.has_decorator:
            self.stats.damage_multiplier *= 1.3
        
        complexity_bonus = {
            "O(1)": 0.5,
            "O(n)": 1.0,
            "O(n^2)": 1.5,
            "O(n^3)": 2.0,
        }
        self.stats.damage_multiplier *= complexity_bonus.get(self._analysis.complexity_estimate, 1.0)
    
    def get_analysis(self) -> CodeAnalysis:
        return self._analysis
    
    def get_compiled_function(self) -> Optional[Callable]:
        if self._compiled_function is None:
            self._compiled_function = code_sandbox.extract_function(
                self.code_snippet, self.function_name
            )
        return self._compiled_function
    
    def execute(self, context: Dict[str, Any] = None):
        result = code_sandbox.execute(
            self.code_snippet,
            context=context,
            function_name=self.function_name
        )
        return result
    
    def get_code_preview(self) -> str:
        lines = self.code_snippet.strip().split('\n')
        if len(lines) <= 5:
            return self.code_snippet
        return '\n'.join(lines[:3]) + '\n...'
    
    def get_feature_description(self) -> str:
        if not self._analysis or not self._analysis.features:
            return "无特殊特征"
        
        feature_names = {
            CodeFeature.RECURSION: "递归",
            CodeFeature.ITERATION: "迭代",
            CodeFeature.RECURSION_AND_ITERATION: "递归+迭代",
            CodeFeature.DECORATOR: "装饰器",
            CodeFeature.LAMBDA: "Lambda",
            CodeFeature.LIST_COMPREHENSION: "列表推导",
            CodeFeature.GENERATOR: "生成器",
            CodeFeature.METACLASS: "元类",
            CodeFeature.CLOSURE: "闭包",
            CodeFeature.BUILTIN_HIGH_ORDER: "高阶函数",
        }
        
        features = [feature_names.get(f, f.value) for f in self._analysis.features]
        return ", ".join(features)
    
    def __str__(self) -> str:
        base = super().__str__()
        features = self.get_feature_description()
        complexity = self._analysis.complexity_estimate if self._analysis else "?"
        return f"{base} (复杂度: {complexity}, 特征: {features})"


class CodeDefense(Item):
    def __init__(self, item_id: str, name: str, description: str,
                 rarity: ItemRarity, code_snippet: str,
                 function_name: str, stats: ItemStats = None):
        super().__init__(item_id, name, description, ItemType.CODE_DEFENSE, rarity, stats)
        self.code_snippet = code_snippet
        self.function_name = function_name
        self._analysis: Optional[CodeAnalysis] = None
        self._analyze()
    
    def _analyze(self):
        self._analysis = code_sandbox.analyze_code(self.code_snippet)
        if self._analysis.features:
            self.stats.code_features = self._analysis.features.copy()


class CodeUtility(Item):
    def __init__(self, item_id: str, name: str, description: str,
                 rarity: ItemRarity, code_snippet: str,
                 function_name: str, stats: ItemStats = None):
        super().__init__(item_id, name, description, ItemType.CODE_UTILITY, rarity, stats)
        self.code_snippet = code_snippet
        self.function_name = function_name
        self._analysis: Optional[CodeAnalysis] = None
        self._analyze()
    
    def _analyze(self):
        self._analysis = code_sandbox.analyze_code(self.code_snippet)
