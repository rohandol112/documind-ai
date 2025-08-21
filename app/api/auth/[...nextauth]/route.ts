
import NextAuth, { NextAuthOptions } from "next-auth";
import GoogleProvider from "next-auth/providers/google";
import CredentialsProvider from "next-auth/providers/credentials";
import clientPromise from "../../../../lib/mongodb";
import bcrypt from "bcryptjs";

export const authOptions: NextAuthOptions = {
  providers: [
    GoogleProvider({
      clientId: process.env.GOOGLE_CLIENT_ID!,
      clientSecret: process.env.GOOGLE_CLIENT_SECRET!,
    }),
    CredentialsProvider({
      name: "credentials",
      credentials: {
        email: { label: "Email", type: "email" },
        password: { label: "Password", type: "password" }
      },
      async authorize(credentials) {
        if (!credentials?.email || !credentials?.password) {
          return null;
        }

        try {
          const client = await clientPromise;
          const users = client.db().collection("users");
          
          const user = await users.findOne({ email: credentials.email });
          
          if (!user || !user.password) {
            return null;
          }

          const isPasswordValid = await bcrypt.compare(credentials.password, user.password);
          
          if (!isPasswordValid) {
            return null;
          }

          return {
            id: user._id.toString(),
            email: user.email,
            name: user.name,
          };
        } catch (error) {
          console.error("Authorization error:", error);
          return null;
        }
      }
    })
  ],
  secret: process.env.NEXTAUTH_SECRET,
  session: {
    strategy: "jwt",
  },
  jwt: {
    maxAge: 30 * 24 * 60 * 60, // 30 days
  },
  callbacks: {
    async signIn({ user, account, profile }) {
      console.log("SignIn callback called:", { 
        provider: account?.provider, 
        userEmail: user?.email || profile?.email 
      });
      
      // For OAuth providers (like Google), save user to database
      if (account?.provider === "google" && profile) {
        try {
          const client = await clientPromise;
          const users = client.db().collection("users");
          
          const existingUser = await users.findOne({ 
            $or: [
              { email: profile.email },
              { googleId: account.providerAccountId }
            ]
          });
          
          if (!existingUser) {
            // Create new user in database
            const newUser = {
              email: profile.email,
              name: profile.name,
              image: (profile as any).picture,
              googleId: account.providerAccountId,
              provider: "google",
              emailVerified: (profile as any).email_verified || false,
              createdAt: new Date(),
              updatedAt: new Date()
            };
            
            const result = await users.insertOne(newUser);
            console.log("New Google user saved to MongoDB:", { 
              email: profile.email, 
              userId: result.insertedId 
            });
            
            // Update user object with database ID
            user.id = result.insertedId.toString();
          } else {
            // Update existing user info
            await users.updateOne(
              { _id: existingUser._id },
              {
                $set: {
                  name: profile.name,
                  image: (profile as any).picture,
                  updatedAt: new Date()
                }
              }
            );
            
            console.log("Existing Google user updated in MongoDB:", { 
              email: profile.email, 
              userId: existingUser._id 
            });
            
            // Update user object with database ID
            user.id = existingUser._id.toString();
          }
          
          console.log("Google OAuth sign in approved and user saved/updated");
          return true;
        } catch (error) {
          console.error("Error saving Google user to MongoDB:", error);
          // Still allow sign in even if database save fails
          return true;
        }
      }
      
      // For credentials, allow if user exists
      if (account?.provider === "credentials") {
        return !!user;
      }
      
      return true;
    },
    async jwt({ token, user, account, profile, isNewUser }) {
      // Persist user data to the token right after signin
      if (account && user) {
        console.log("JWT callback - storing user data:", {
          provider: account.provider,
          userId: user.id,
          userEmail: user.email
        });
        
        token.accessToken = account.access_token;
        token.provider = account.provider;
        
        // Use database user ID for both OAuth and credentials
        token.userId = user.id;
        token.email = user.email;
        token.name = user.name;
        
        // For Google OAuth, also store profile picture
        if (account.provider === "google" && (profile || user.image)) {
          token.picture = user.image || (profile as any)?.picture;
        }
      }
      return token;
    },
    async session({ session, token, user }) {
      // Send properties to the client
      if (token && session.user) {
        console.log("Session callback - setting session data:", {
          provider: token.provider,
          userId: token.userId
        });
        
        (session.user as any).id = token.userId || token.sub;
        session.user.email = token.email as string;
        session.user.name = token.name as string;
        session.user.image = (token.picture as string) || session.user.image;
        (session as any).accessToken = token.accessToken;
        (session as any).provider = token.provider;
      }
      return session;
    },
    async redirect({ url, baseUrl }) {
      // Allows relative callback URLs
      if (url.startsWith("/")) return `${baseUrl}${url}`;
      // Allows callback URLs on the same origin
      else if (new URL(url).origin === baseUrl) return url;
      return baseUrl + "/dashboard";
    },
  },
  pages: {
    signIn: "/auth/login",
    error: "/auth/login",
  },
  events: {
    async signIn(message) {
      console.log("SignIn event:", message);
    },
    async signOut(message) {
      console.log("SignOut event:", message);
    },
  },
  debug: process.env.NODE_ENV === "development",
};

const handler = NextAuth(authOptions);
export { handler as GET, handler as POST };
