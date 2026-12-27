from mcp.server.fastmcp import FastMCP
from .commerce import search,get_menu,cart,set_cart,preview,place,track
mcp=FastMCP("Twiggy Genie",stateless_http=True,json_response=True)
@mcp.tool()
def search_restaurants(query:str="",cuisine:str="",min_rating:float=0)->list:
    """Search restaurants by name, cuisine and minimum rating."""
    return search(query,cuisine,min_rating)
@mcp.tool()
def get_menu_tool(restaurant_id:str)->dict:
    """Get available dishes with price, diet and allergen information."""
    return get_menu(restaurant_id)
@mcp.tool()
def add_to_cart_tool(user_id:str,dish_id:str,quantity:int)->dict:
    """Set the quantity for a dish in this user's cart; zero removes it."""
    return set_cart(user_id,dish_id,quantity)
@mcp.tool()
def view_cart_tool(user_id:str)->dict:
    """View a user's cart and subtotal."""
    return cart(user_id)
@mcp.tool()
def preview_order_tool(user_id:str,address:str="")->dict:
    """Create a five-minute confirmation token. Does not place an order."""
    return preview(user_id,address or None)
@mcp.tool()
def place_order_tool(user_id:str,confirmation_token:str)->dict:
    """Place an order using a valid preview confirmation token."""
    return place(user_id,confirmation_token)
@mcp.tool()
def track_order_tool(user_id:str,order_id:str)->dict:
    """Track an order owned by the given user."""
    return track(user_id,order_id)
