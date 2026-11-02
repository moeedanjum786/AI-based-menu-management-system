from pydantic import BaseModel, Field
from typing import List, Optional

class RestaurantResponse(BaseModel):
    id: int
    name: str
    tagline: Optional[str] = None
    logoUrl: Optional[str] = "/branding/logo.png"
    taxRate: float = 0.16
    serviceChargeRate: float = 0.05

class TableResponse(BaseModel):
    id: int
    tableNumber: str
    seatingCapacity: int
    isActive: bool
    assignedServer: str
    areaName: Optional[str] = None

class MenuItemResponse(BaseModel):
    id: int
    name: str
    description: str
    category: str
    price: float
    available: bool
    imageUrl: str
    avgRating: float
    reviewCount: int
    positiveShare: int
    cuisineName: Optional[str] = None
    isTopPick: Optional[bool] = False
    isChefChoice: Optional[bool] = False
    badgeLabel: Optional[str] = None
    prepTime: Optional[str] = "20-25 mins"
    serves: Optional[str] = "Serves 2"
    spiceLevel: Optional[str] = "Medium Spice"
    dietaryTags: Optional[List[str]] = []
    heritageRecipeNote: Optional[str] = None
    ratingBreakdown: Optional[dict] = None
    featuredReviews: Optional[List[dict]] = []

class MenuResponse(BaseModel):
    restaurant: RestaurantResponse
    table: TableResponse
    items: List[MenuItemResponse]
    categories: List[str]

class OrderItemInput(BaseModel):
    itemId: int = Field(alias="itemId")
    quantity: int
    portionSelection: Optional[str] = None

class CreateOrderPayload(BaseModel):
    tableId: int
    tableNumber: str
    items: List[dict] # CartItems
    budgetMode: str = "none" # "none" | "set"
    budgetAmount: float = 0.0
    subtotal: float
    taxAmount: float
    serviceCharge: float
    grandTotal: float
    isOverBudget: bool = False
    customerAcceptedOverbudget: bool = False
    specialInstructions: Optional[str] = ""

class DishReviewItem(BaseModel):
    itemId: int
    rating: int
    selectedImpressions: List[str] = []
    comment: Optional[str] = ""

class ReviewSubmissionPayload(BaseModel):
    orderId: int
    dishReviews: List[DishReviewItem]
    serviceRating: int = 5
    tipAmount: float = 0.0
