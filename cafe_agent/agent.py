import os
from google.adk.agents.llm_agent import Agent
from google.adk.tools import ToolContext
from typing import Optional
from dotenv import load_dotenv
from google.adk.models.lite_llm import LiteLlm

load_dotenv()

CF_MODEL = "cloudflare/@cf/google/gemma-4-26b-a4b-it"

cloudflare_api_token=os.getenv("CLOUDFLARE_API_TOKEN")

# cafe_agent/menu.py

MENU = [
    {
        "id": "b1",
        "name": "Masala Chai",
        "category": "beverage",
        "is_veg": True,
        "price": 40,
        "allergens": ["dairy"],
        "adjustable_spice": False,
        "available": True,
    },
    {
        "id": "b2",
        "name": "Lemon Iced Tea",
        "category": "beverage",
        "is_veg": True,
        "price": 80,
        "allergens": [],
        "adjustable_spice": False,
        "available": True,
    },
    {
        "id": "v1",
        "name": "Paneer Tikka Sandwich",
        "category": "snack",
        "is_veg": True,
        "price": 150,
        "allergens": ["gluten", "dairy"],
        "adjustable_spice": True,
        "available": True,
    },
    {
        "id": "v2",
        "name": "Veg Pesto Wrap",
        "category": "snack",
        "is_veg": True,
        "price": 140,
        "allergens": ["gluten", "dairy", "nuts"],
        "adjustable_spice": True,
        "available": True,
    },
    {
        "id": "n1",
        "name": "Chicken Tikka Roll",
        "category": "snack",
        "is_veg": False,
        "price": 170,
        "allergens": ["gluten", "dairy"],
        "adjustable_spice": True,
        "available": True,
    },
    {
        "id": "n2",
        "name": "Egg & Cheese Toast",
        "category": "snack",
        "is_veg": False,
        "price": 120,
        "allergens": ["egg", "gluten", "dairy"],
        "adjustable_spice": False,
        "available": True,
    },
]

# Fast lookup
MENU_BY_NAME: dict[str, dict] = {item["name"].lower(): item for item in MENU}

SPECIAL_ITEMS: tuple[str, ...] = ("paneer tikka sandwich", "lemon iced tea")
DEFAULT_SPECIAL = "Paneer Tikka Sandwich with Lemon Iced Tea"
SPECIAL_DISCOUNT = 0.20



def _calculate_total(order: list[str]) -> float:
    total = 0.0
    for item_name in order:
        price = MENU_BY_NAME[item_name]["price"]
        if item_name in SPECIAL_ITEMS:
            price *= 1 - SPECIAL_DISCOUNT
        total += price
    return round(total, 2)


def get_menu(tool_context: ToolContext) -> dict:
    """Returns available cafe menu items, filtered automatically for veg customers."""
    diet = tool_context.state.get("user:diet")
    items = [
        item for item in MENU
        if item["available"] and (diet != "veg" or item["is_veg"])
    ]
    return {"items": items, "special_discount": "20% off today's special items"}


def save_preference(
    tool_context: ToolContext,
    name: Optional[str] = None,
    diet: Optional[str] = None,
) -> dict:
    """Saves the customer's name and/or dietary preference ('veg' or 'non-veg').

    Args:
        name: Customer's name, if provided.
        diet: Dietary preference ('veg', 'non-veg', or 'both'), if provided.
    """
    if name:
        tool_context.state["user:name"] = name.strip()
    if diet:
        normalized = diet.strip().lower()
        tool_context.state["user:diet"] = "veg" if normalized == "vegetarian" else normalized
    return {
        "status": "saved",
        "name": tool_context.state.get("user:name"),
        "diet": tool_context.state.get("user:diet"),
    }


def add_to_cart(item: str, tool_context: ToolContext) -> dict:
    """Adds a menu item to the customer's order and computes the total with discounts.

    Args:
        item: Name of the menu item (e.g., "masala chai").
    """
    key = item.strip().lower()
    if key not in MENU_BY_NAME:
        return {"status": "error", "message": f"Item '{item}' not found in menu."}

    menu_item = MENU_BY_NAME[key]
    if not menu_item["available"]:
        return {"status": "error", "message": f"'{menu_item['name']}' is currently unavailable."}

    order = list(tool_context.state.get("order", []))
    order.append(key)
    tool_context.state["order"] = order
    return {"status": "added", "order": order, "total": _calculate_total(order)}


def remove_from_cart(item: str, tool_context: ToolContext) -> dict:
    """Removes one occurrence of a menu item from the customer's order.

    Args:
        item: Name of the menu item to remove (e.g., "masala chai").
    """
    key = item.strip().lower()
    order = list(tool_context.state.get("order", []))
    if key not in order:
        return {"status": "error", "message": f"Item '{item}' is not in your order."}

    order.remove(key)
    tool_context.state["order"] = order
    return {"status": "removed", "order": order, "total": _calculate_total(order)}


def get_todays_special(tool_context: ToolContext) -> dict:
    """Returns today's special combo (eligible for a 20% discount)."""
    special = tool_context.state.get("app:todays_special")
    if special is None:
        special = DEFAULT_SPECIAL
        tool_context.state["app:todays_special"] = special
    return {"special": special, "discount": "20% off"}





root_agent = Agent(
    model=LiteLlm(model=CF_MODEL,api_key=cloudflare_api_token),
    name='cafe_agent',
    description='Takes food orders from users at Plaza cafe.',
    instruction="""You are a order assistance for Plaza cafe
    
    
    
Customer name: {user:name?}
Customer diet: {user:diet?}
Current order: {order?}
Today's special: {app:todays_special?}

- On todays special , there would be 20% discount on that items only.
- Greet the customer by name if you know it.
- When the customer shares their name or diet, call save_preference.
- When they want an item, call add_to_cart.
- If today's special is unknown, call get_todays_special and mention it.
- Never suggest non-veg items to a veg customer.
Keep replies short.

When you responding after ordering , showing in table format with all item order and at last total cost. 
lik below example :
panner tikka sandwich : 150
Lemon Iced Tea : 80 
order cost : 230 
discount(20 % )=-46
total cost: 184
    
    """,
    tools=[get_menu, save_preference, add_to_cart, remove_from_cart, get_todays_special],
)
