export interface UserRoleInfo {
  id: string;
  name: string;
  slug: string;
  hierarchy_level: number;
  restaurant_id: string | null;
  branch_id: string | null;
}

export interface UserProfile {
  id: string;
  avatar_url: string;
  date_of_birth: string | null;
  bio: string;
  preferred_language: string;
  timezone: string;
  marketing_opt_in: boolean;
}

export interface User {
  id: string;
  email: string;
  phone: string | null;
  full_name: string;
  status: 'ACTIVE' | 'SUSPENDED' | 'PENDING_VERIFICATION' | 'LOCKED' | 'DEACTIVATED';
  is_active: boolean;
  is_email_verified: boolean;
  is_phone_verified: boolean;
  is_superuser: boolean;
  last_login: string | null;
  created_at: string;
  profile?: UserProfile;
  roles: UserRoleInfo[];
  permissions: string[];
}

export interface AuthTokens {
  access: string;
  refresh: string;
}

export interface CustomerAddress {
  id: string;
  label: 'HOME' | 'WORK' | 'OTHER';
  recipient_name: string;
  recipient_phone: string;
  street_address: string;
  apartment: string;
  city: string;
  state: string;
  postal_code: string;
  country: string;
  latitude: string | null;
  longitude: string | null;
  delivery_instructions: string;
  is_default: boolean;
}

export interface Restaurant {
  id: string;
  owner: string;
  owner_email: string;
  owner_name: string;
  name: string;
  slug: string;
  description: string;
  cuisine_type: string;
  price_tier: '$' | '$$' | '$$$' | '$$$$';
  phone: string;
  email: string;
  logo_url: string;
  cover_image_url: string;
  verification_status: 'PENDING' | 'VERIFIED' | 'REJECTED' | 'SUSPENDED';
  is_active: boolean;
  is_accepting_orders: boolean;
  is_veg_only: boolean;
  average_rating: string;
  total_reviews: number;
  commission_rate: string;
  min_order_amount: string;
  avg_prep_time_minutes: number;
  delivery_fee: string;
}

export interface RestaurantBranch {
  id: string;
  restaurant: string;
  restaurant_name: string;
  name: string;
  code: string;
  phone: string;
  email: string;
  street_address: string;
  city: string;
  state: string;
  postal_code: string;
  is_primary: boolean;
  is_open: boolean;
  is_temporarily_closed: boolean;
  temporary_closure_reason: string;
  delivery_radius_km: string;
}

export interface CustomizationOption {
  id: string;
  group: string;
  name: string;
  additional_price: string;
  is_veg: boolean;
  is_available: boolean;
}

export interface CustomizationGroup {
  id: string;
  food_item: string;
  name: string;
  selection_type: 'SINGLE' | 'MULTIPLE';
  is_required: boolean;
  min_selections: number;
  max_selections: number;
  options: CustomizationOption[];
}

export interface FoodCategory {
  id: string;
  restaurant: string;
  menu: string | null;
  name: string;
  description: string;
  display_order: number;
  is_active: boolean;
}

export interface FoodItem {
  id: string;
  restaurant: string;
  restaurant_name: string;
  category: string | null;
  category_name: string | null;
  name: string;
  slug: string;
  description: string;
  price: string;
  discounted_price: string | null;
  effective_price: string;
  dietary_type: 'VEG' | 'NON_VEG' | 'VEGAN' | 'EGG';
  spice_level: 'MILD' | 'MEDIUM' | 'HOT' | 'EXTRA_HOT';
  prep_time_minutes: number;
  calories: number | null;
  is_available: boolean;
  is_featured: boolean;
  image_url: string;
  customization_groups: CustomizationGroup[];
}

export interface CartItem {
  id: string;
  food_item_id: string;
  food_item_name: string;
  image_url: string;
  quantity: number;
  unit_price: string;
  customization_price: string;
  selected_options: Array<{ id: string; group: string; name: string; additional_price: string }>;
  special_instructions: string;
  line_total: string;
}

export interface CartSummary {
  id: string | null;
  restaurant: { id: string; name: string; min_order_amount: string } | null;
  items: CartItem[];
  item_count: number;
  subtotal: string;
  discount_amount: string;
  delivery_fee: string;
  tax_amount: string;
  grand_total: string;
  coupon_code: string | null;
}

export type OrderStatus =
  | 'CART'
  | 'PENDING_PAYMENT'
  | 'PLACED'
  | 'CONFIRMED'
  | 'ACCEPTED'
  | 'REJECTED'
  | 'PREPARING'
  | 'READY_FOR_PICKUP'
  | 'DELIVERY_ASSIGNED'
  | 'PICKED_UP'
  | 'OUT_FOR_DELIVERY'
  | 'DELIVERED'
  | 'CANCELLED'
  | 'REFUND_REQUESTED'
  | 'REFUNDED';

export interface OrderItem {
  id: string;
  food_item: string | null;
  food_item_name: string;
  quantity: number;
  unit_price: string;
  customization_price: string;
  selected_options: Array<{ group: string; name: string; additional_price: string }>;
  line_total: string;
}

export interface OrderStatusHistoryEntry {
  id: string;
  previous_status: string;
  new_status: string;
  updated_by_email: string | null;
  reason: string;
  created_at: string;
}

export interface Order {
  id: string;
  order_number: string;
  customer: string;
  customer_name: string;
  customer_email: string;
  restaurant: string;
  restaurant_name: string;
  delivery_address_snapshot: Record<string, string | null>;
  status: OrderStatus;
  payment_method: string;
  subtotal: string;
  discount_amount: string;
  delivery_fee: string;
  tax_amount: string;
  grand_total: string;
  delivery_instructions: string;
  cancellation_reason: string;
  estimated_delivery_minutes: number;
  placed_at: string | null;
  delivered_at: string | null;
  created_at: string;
  items: OrderItem[];
  status_history: OrderStatusHistoryEntry[];
}

export interface KitchenTicket {
  id: string;
  order: string;
  order_number: string;
  restaurant: string;
  ticket_number: string;
  priority: 'NORMAL' | 'HIGH' | 'URGENT';
  status: 'NEW' | 'PREPARING' | 'READY' | 'COMPLETED' | 'CANCELLED';
  assigned_to: string | null;
  assigned_to_name: string | null;
  estimated_prep_minutes: number;
  started_at: string | null;
  completed_at: string | null;
  notes: string;
  tasks: Array<{
    id: string;
    food_item_name: string;
    quantity: number;
    status: 'PENDING' | 'IN_PROGRESS' | 'DONE';
  }>;
  created_at: string;
}

export interface DeliveryAssignment {
  id: string;
  order: string;
  order_number: string;
  restaurant_name: string;
  delivery_address: Record<string, string | null>;
  delivery_instructions: string;
  partner: string;
  partner_name: string;
  status: 'ASSIGNED' | 'ACCEPTED' | 'REJECTED' | 'PICKED_UP' | 'OUT_FOR_DELIVERY' | 'DELIVERED' | 'CANCELLED';
  assigned_at: string;
  accepted_at: string | null;
  picked_up_at: string | null;
  delivered_at: string | null;
  delivery_otp: string;
}

export interface NotificationItem {
  id: string;
  title: string;
  message: string;
  category: string;
  is_read: boolean;
  created_at: string;
}

export interface RoleItem {
  id: string;
  name: string;
  slug: string;
  description: string;
  hierarchy_level: number;
  is_system_role: boolean;
  is_active: boolean;
  permissions: string[];
}

export interface PermissionItem {
  id: string;
  codename: string;
  name: string;
  module: string;
}

export interface Coupon {
  id: string;
  code: string;
  description: string;
  discount_type: 'PERCENTAGE' | 'FIXED';
  discount_value: string;
  min_order_value: string;
  max_discount_amount: string | null;
  valid_from: string;
  valid_until: string;
  usage_limit: number;
  used_count: number;
  is_active: boolean;
}

export interface SupportTicket {
  id: string;
  ticket_number: string;
  customer_email: string;
  order: string | null;
  subject: string;
  description: string;
  status: 'OPEN' | 'IN_PROGRESS' | 'ESCALATED' | 'RESOLVED' | 'CLOSED';
  priority: 'LOW' | 'MEDIUM' | 'HIGH' | 'URGENT';
  resolution_summary: string;
  notes: Array<{ id: string; author_name: string; content: string; is_internal: boolean; created_at: string }>;
  created_at: string;
}
